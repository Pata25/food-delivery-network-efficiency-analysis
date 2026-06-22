"""
Food Delivery Network — Synthetic Data Generator
Generates 10,000 rows of realistic, pattern-rich data across 3 datasets.
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import random

np.random.seed(42)
random.seed(42)

N = 10_000

# ─── Config ──────────────────────────────────────────────────────────────────
CITY_ZONES   = ["Downtown", "Suburbs", "Airport", "University", "Industrial"]
ISSUE_CATS   = ["Wrong Item", "Late Delivery", "Missing Item",
                "Cold Food", "Spilled Food", "App Issue", "Payment Error"]
RESTAURANT_N = 200
COURIER_N    = 500

ZONE_WEIGHTS = [0.35, 0.30, 0.10, 0.15, 0.10]   # zone order popularity
_hw = {0:0.01,1:0.005,2:0.003,3:0.002,4:0.002,5:0.005,
       6:0.01, 7:0.03, 8:0.04, 9:0.035,10:0.03,11:0.05,
       12:0.09,13:0.08,14:0.05,15:0.04, 16:0.04,17:0.06,
       18:0.10,19:0.10,20:0.08,21:0.06, 22:0.04,23:0.02}
_s = sum(_hw.values())
HOUR_WEIGHTS = {k: v/_s for k, v in _hw.items()}

# restaurant tier affects quality and prep speed
rest_tier = np.random.choice(["premium","standard","budget"],
                              size=RESTAURANT_N, p=[0.2,0.5,0.3])
rest_df = pd.DataFrame({
    "restaurant_id": [f"R{i:04d}" for i in range(1, RESTAURANT_N+1)],
    "tier": rest_tier
})

courier_skill = np.random.choice(["expert","average","new"],
                                  size=COURIER_N, p=[0.25,0.55,0.20])

# ─── orders.csv ──────────────────────────────────────────────────────────────
order_ids     = [f"ORD{i:06d}" for i in range(1, N+1)]
restaurant_ids = np.random.choice(rest_df["restaurant_id"], size=N)
courier_ids    = [f"C{i:04d}" for i in np.random.randint(1, COURIER_N+1, N)]
city_zones     = np.random.choice(CITY_ZONES, size=N, p=ZONE_WEIGHTS)

# order value varies by zone
order_values = np.where(
    city_zones == "Downtown",
    np.random.normal(620, 180, N),
    np.where(city_zones == "University",
             np.random.normal(280, 80, N),
             np.random.normal(450, 150, N))
).clip(80, 2500).round(2)

# distance varies by zone
dist_means = {"Downtown":2.5,"Suburbs":7.0,"Airport":12.0,
              "University":3.5,"Industrial":9.0}
distances  = np.array([
    max(0.5, np.random.normal(dist_means[z], dist_means[z]*0.4))
    for z in city_zones
]).round(2)

orders = pd.DataFrame({
    "order_id":            order_ids,
    "restaurant_id":       restaurant_ids,
    "courier_id":          courier_ids,
    "order_value":         order_values,
    "customer_distance_km":distances,
    "city_zone":           city_zones,
})

# ─── order_timestamps.csv ────────────────────────────────────────────────────
hours  = np.random.choice(list(HOUR_WEIGHTS.keys()), size=N,
                          p=list(HOUR_WEIGHTS.values()))
days   = np.random.randint(0, 90, N)   # last 90 days
base_date = datetime(2024, 10, 1)

placed_at = [
    base_date + timedelta(days=int(d), hours=int(h),
                          minutes=random.randint(0,59),
                          seconds=random.randint(0,59))
    for d, h in zip(days, hours)
]

# restaurant acceptance delay (premium faster)
rest_tiers = pd.Series(restaurant_ids).map(
    rest_df.set_index("restaurant_id")["tier"]).values
accept_delay = np.where(rest_tiers=="premium",
                        np.random.normal(3,1,N),
                        np.where(rest_tiers=="standard",
                                 np.random.normal(6,2,N),
                                 np.random.normal(10,4,N))).clip(1,20)

# prep time: longer for premium menus, lunch/dinner peaks add load
peak_bonus = np.where(np.isin(hours,[12,13,18,19,20]), 
                       np.random.normal(5,2,N), 0)
prep_time  = np.where(rest_tiers=="premium",
                      np.random.normal(22,5,N),
                      np.where(rest_tiers=="standard",
                               np.random.normal(18,5,N),
                               np.random.normal(14,4,N))) + peak_bonus
prep_time  = prep_time.clip(5, 60)

# courier arrival — distance + traffic (Industrial zone slowest)
zone_traffic = np.where(city_zones=="Downtown", np.random.normal(8,3,N),
               np.where(city_zones=="Industrial", np.random.normal(15,5,N),
               np.random.normal(10,4,N)))
courier_map  = {f"C{i:04d}": skill
                for i, skill in enumerate(courier_skill, 1)}
c_skill      = pd.Series(courier_ids).map(
    lambda x: courier_map.get(x,"average")).values
courier_bonus = np.where(c_skill=="expert", -2,
                np.where(c_skill=="new", 3, 0))
courier_arrive = (zone_traffic + courier_bonus).clip(3, 40)

# last-mile delivery time
delivery_time = (distances * 3.5 + np.random.normal(5, 2, N) +
                 np.where(c_skill=="expert", -2,
                 np.where(c_skill=="new", 4, 0))).clip(3, 60)

restaurant_accepted_at = [p + timedelta(minutes=float(a))
                          for p, a in zip(placed_at, accept_delay)]
prep_completed_at      = [r + timedelta(minutes=float(pt))
                          for r, pt in zip(restaurant_accepted_at, prep_time)]
courier_arrived_at     = [pc + timedelta(minutes=float(ca))
                          for pc, ca in zip(prep_completed_at, courier_arrive)]
delivered_at           = [ca + timedelta(minutes=float(dt))
                          for ca, dt in zip(courier_arrived_at, delivery_time)]

timestamps = pd.DataFrame({
    "order_id":               order_ids,
    "placed_at":              placed_at,
    "restaurant_accepted_at": restaurant_accepted_at,
    "prep_completed_at":      prep_completed_at,
    "courier_arrived_at":     courier_arrived_at,
    "delivered_at":           delivered_at,
})

# ─── customer_support.csv ────────────────────────────────────────────────────
# ~18% of orders generate a support ticket
ticket_mask   = np.random.random(N) < 0.18
ticket_orders = np.array(order_ids)[ticket_mask]
n_tickets     = ticket_mask.sum()

# issue category weights — late delivery most common
issue_probs = [0.12, 0.35, 0.20, 0.15, 0.05, 0.08, 0.05]
issues      = np.random.choice(ISSUE_CATS, size=n_tickets, p=issue_probs)

# refund amount correlated with issue type
refund_map = {
    "Wrong Item":     (200, 80),
    "Late Delivery":  (80,  40),
    "Missing Item":   (180, 60),
    "Cold Food":      (120, 50),
    "Spilled Food":   (250, 90),
    "App Issue":      (0,   0),
    "Payment Error":  (50,  30),
}
refunds = np.array([
    max(0, np.random.normal(*refund_map[iss]))
    for iss in issues
]).round(2)

support = pd.DataFrame({
    "ticket_id":    [f"TKT{i:06d}" for i in range(1, n_tickets+1)],
    "order_id":     ticket_orders,
    "issue_category": issues,
    "refund_amount":  refunds,
})

# ─── Save ────────────────────────────────────────────────────────────────────
orders.to_csv("/home/claude/food_delivery_analytics/data/orders.csv", index=False)
timestamps.to_csv("/home/claude/food_delivery_analytics/data/order_timestamps.csv", index=False)
support.to_csv("/home/claude/food_delivery_analytics/data/customer_support.csv", index=False)

print(f"✅ orders.csv         → {len(orders):,} rows")
print(f"✅ order_timestamps.csv → {len(timestamps):,} rows")
print(f"✅ customer_support.csv → {len(support):,} rows  ({n_tickets} tickets / {ticket_mask.mean()*100:.1f}% ticket rate)")
print("\nSample order values:", orders["order_value"].describe().round(2).to_dict())

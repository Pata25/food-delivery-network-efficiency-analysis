# 🛵 Food Delivery Network Efficiency & Defect Analysis

A professional **Data Analytics Portfolio Project** simulating an end-to-end food delivery platform (à la Swiggy / Zomato / DoorDash). Includes a synthetic dataset generator and an interactive Streamlit dashboard built for portfolio showcasing.

---

## 📸 Dashboard Sections

| Section | What it shows |
|---|---|
| **Executive KPIs** | Orders, GMV, avg delivery time, SLA breach %, ticket rate, refunds |
| **Delivery Time Analysis** | Distribution histogram, hourly patterns, weekly trend vs volume |
| **Bottleneck Analysis** | Per-stage time breakdown, zone comparison, SLA breach heatmap |
| **Restaurant Performance** | Top restaurants by GMV, prep time vs ticket rate scatter, zone box plots |
| **Defect & Refund Analysis** | Issue category donut, refund by issue, zone×hour ticket heatmap |
| **Courier Performance** | Last-mile distribution, distance vs time scatter, top/bottom tables |
| **Revenue Intelligence** | Zone revenue share, order value violin, refund leakage % |

---

## 🗂️ Project Structure

```
food_delivery_analytics/
├── dashboard.py          # Streamlit dashboard (main entry point)
├── generate_data.py      # Synthetic dataset generator
├── requirements.txt
├── README.md
└── data/
    ├── orders.csv             # 10,000 orders
    ├── order_timestamps.csv   # Full timestamp funnel per order
    └── customer_support.csv   # ~1,800 support tickets
```

---

## ⚡ Quick Start

```bash
# 1. Clone the repo
git clone https://github.com/YOUR_USERNAME/food-delivery-analytics.git
cd food-delivery-analytics

# 2. Install dependencies
pip install -r requirements.txt

# 3. Generate datasets (already included, but re-run any time)
python generate_data.py

# 4. Launch the dashboard
streamlit run dashboard.py
```

Then open **http://localhost:8501** in your browser.

---

## 📊 Dataset Overview

### `orders.csv`
| Column | Description |
|---|---|
| `order_id` | Unique order identifier |
| `restaurant_id` | Restaurant (R0001–R0200) |
| `courier_id` | Courier (C0001–C0500) |
| `order_value` | Order GMV in ₹ |
| `customer_distance_km` | Distance to customer |
| `city_zone` | Downtown / Suburbs / Airport / University / Industrial |

### `order_timestamps.csv`
| Column | Description |
|---|---|
| `placed_at` | When customer placed the order |
| `restaurant_accepted_at` | Restaurant confirmed |
| `prep_completed_at` | Food ready for pickup |
| `courier_arrived_at` | Courier reached restaurant |
| `delivered_at` | Order delivered to customer |

### `customer_support.csv`
| Column | Description |
|---|---|
| `ticket_id` | Unique ticket ID |
| `order_id` | Linked order |
| `issue_category` | Type of complaint |
| `refund_amount` | Refund issued (₹) |

---

## 🔑 Key Business Insights Surfaced

- **Peak SLA breach windows** — dinner rush (18:00–20:00) has 30%+ higher breach rates
- **Airport zone** has the longest total delivery time despite lower order volume
- **Premium restaurants** accept orders 2× faster but have longer prep times
- **"Late Delivery"** is the #1 ticket driver — accounts for 35% of all complaints
- **New couriers** have 40% more SLA breaches than experienced riders
- Refund leakage is highest in the **Industrial zone** (furthest distance, most cold food complaints)

---

## 🛠️ Tech Stack

- **Python 3.10+**
- **Pandas / NumPy** — data generation & analysis
- **Streamlit** — dashboard framework
- **Plotly** — interactive visualisations

---

## 👤 Author

Built as a portfolio project demonstrating end-to-end analytics: data engineering, exploratory analysis, and business intelligence storytelling.

Feel free to fork, extend, or use as inspiration! ⭐

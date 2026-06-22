"""
Food Delivery Network Efficiency & Defect Analysis
====================================================
100% Python. Streamlit (UI/layout) + Plotly (charts) only.
No JS/HTML files, no external templating language — the only non-Python
string in this file is a CSS block passed to st.markdown(), which is the
standard, supported way to style a Streamlit app and is itself just a
Python string literal.

Visual language: internal analytics tool (Looker / Superset / Datadog
style) — dense KPI strip, flat surfaces, restrained accent color, no
emoji-as-UI, monospace numerics.
"""

import os
import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ─────────────────────────────────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="FoodFlow Analytics",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────────────────────────────────
# DESIGN TOKENS — single source of truth for color/spacing
# ─────────────────────────────────────────────────────────────────────────
C = {
    "bg":         "#0a0c10",
    "surface":    "#10131a",
    "surface2":   "#161a24",
    "border":     "#1f2430",
    "border_lt":  "#2a3040",
    "accent":     "#5b8def",   # primary — desaturated product blue, not violet
    "accent_dim": "#3f63ad",
    "good":       "#2dd4bf",   # teal — success/positive
    "warn":       "#eab308",   # amber — caution
    "bad":        "#f87171",   # red — critical
    "neutral":    "#8b95a7",   # secondary series
    "text":       "#e6e9ef",
    "subtext":    "#8b95a7",
    "muted":      "#4b5363",
}

PALETTE = [C["accent"], C["good"], C["warn"], C["neutral"], C["bad"], C["accent_dim"]]

GRAD_SCALE = [
    [0.0,  C["surface2"]],
    [0.35, C["accent_dim"]],
    [0.7,  C["accent"]],
    [1.0,  C["good"]],
]

FONT_STACK = "-apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO_STACK = "'SF Mono', 'Roboto Mono', Menlo, Consolas, monospace"

LAYOUT = dict(
    paper_bgcolor=C["surface"],
    plot_bgcolor=C["surface"],
    font=dict(color=C["text"], family=FONT_STACK, size=12),
    title_font=dict(size=13, color=C["text"], family=FONT_STACK),
    colorway=PALETTE,
    xaxis=dict(gridcolor=C["border"], zerolinecolor=C["border"],
               linecolor=C["border"], tickfont=dict(color=C["subtext"])),
    yaxis=dict(gridcolor=C["border"], zerolinecolor=C["border"],
               linecolor=C["border"], tickfont=dict(color=C["subtext"])),
    legend=dict(bgcolor="rgba(0,0,0,0)", bordercolor=C["border"],
                font=dict(color=C["subtext"], size=11)),
    margin=dict(l=44, r=20, t=44, b=36),
    hoverlabel=dict(bgcolor=C["surface2"], bordercolor=C["border_lt"],
                     font=dict(color=C["text"], family=FONT_STACK)),
)


# ─────────────────────────────────────────────────────────────────────────
# GLOBAL CSS (string literal — no separate file, no other language runtime)
# ─────────────────────────────────────────────────────────────────────────
st.markdown(f"""
<style>
    html, body, [class*="css"] {{
        font-family: {FONT_STACK};
    }}

    .stApp {{ background-color: {C["bg"]}; }}

    section[data-testid="stSidebar"] {{
        background-color: {C["surface"]};
        border-right: 1px solid {C["border"]};
    }}
    section[data-testid="stSidebar"] .stCaption, section[data-testid="stSidebar"] small {{
        color: {C["subtext"]} !important;
    }}

    /* Top header bar */
    .ff-header {{
        display: flex;
        align-items: baseline;
        justify-content: space-between;
        padding-bottom: 4px;
    }}
    .ff-eyebrow {{
        font-size: 11px;
        font-weight: 600;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: {C["accent"]};
        margin-bottom: 2px;
    }}
    .ff-title {{
        font-size: 26px;
        font-weight: 700;
        color: {C["text"]};
        letter-spacing: -0.01em;
        margin: 0;
    }}
    .ff-sub {{
        color: {C["subtext"]};
        font-size: 13px;
        margin-top: 2px;
    }}
    .ff-badge {{
        display: inline-flex;
        align-items: center;
        gap: 6px;
        font-size: 11px;
        font-weight: 600;
        color: {C["good"]};
        background: rgba(45, 212, 191, 0.10);
        border: 1px solid rgba(45, 212, 191, 0.30);
        border-radius: 5px;
        padding: 4px 10px;
    }}
    .ff-dot {{
        width: 6px; height: 6px; border-radius: 50%;
        background: {C["good"]};
        box-shadow: 0 0 0 2px rgba(45, 212, 191, 0.20);
    }}

    /* Section headers */
    .ff-section {{
        display: flex;
        align-items: center;
        gap: 10px;
        margin: 6px 0 2px 0;
    }}
    .ff-section-index {{
        font-family: {MONO_STACK};
        font-size: 11px;
        color: {C["muted"]};
        border: 1px solid {C["border_lt"]};
        border-radius: 4px;
        padding: 1px 6px;
    }}
    .ff-section-title {{
        font-size: 15px;
        font-weight: 600;
        color: {C["text"]};
        letter-spacing: -0.005em;
    }}
    .ff-section-sub {{
        color: {C["subtext"]};
        font-size: 12.5px;
        margin: 0 0 8px 0;
    }}

    /* KPI cards */
    [data-testid="metric-container"] {{
        background-color: {C["surface2"]};
        border: 1px solid {C["border"]};
        border-radius: 6px;
        padding: 14px 16px 12px 16px;
        box-shadow: 0 1px 0 rgba(0,0,0,0.25);
    }}
    [data-testid="metric-container"] label {{
        color: {C["subtext"]} !important;
        font-size: 10.5px !important;
        font-weight: 600 !important;
        letter-spacing: 0.07em !important;
        text-transform: uppercase !important;
    }}
    [data-testid="metric-container"] [data-testid="stMetricValue"] {{
        color: {C["text"]} !important;
        font-size: 21px !important;
        font-weight: 700 !important;
        font-family: {MONO_STACK} !important;
        letter-spacing: -0.02em;
    }}
    [data-testid="metric-container"] [data-testid="stMetricDelta"] {{
        font-size: 10.5px !important;
        font-family: {MONO_STACK} !important;
    }}

    [data-testid="stDataFrame"] {{
        border: 1px solid {C["border"]};
        border-radius: 6px;
    }}

    hr {{ border-color: {C["border"]} !important; margin: 22px 0 !important; }}

    h2, h3 {{ color: {C["text"]} !important; font-weight: 600 !important; }}

    .js-plotly-plot {{ border-radius: 6px; overflow: hidden; }}

    ::-webkit-scrollbar {{ width: 6px; height: 6px; }}
    ::-webkit-scrollbar-track {{ background: {C["bg"]}; }}
    ::-webkit-scrollbar-thumb {{ background: {C["border_lt"]}; border-radius: 3px; }}
    ::-webkit-scrollbar-thumb:hover {{ background: {C["muted"]}; }}

    div[data-baseweb="tab-list"] {{ gap: 4px; }}
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────────────────────────────────
def apply_layout(fig, height=340, **extra):
    fig.update_layout(**{**LAYOUT, "height": height, **extra})
    return fig


def section(index: str, title: str, subtitle: str = ""):
    st.markdown(
        f'<div class="ff-section">'
        f'<span class="ff-section-index">{index}</span>'
        f'<span class="ff-section-title">{title}</span>'
        f'</div>',
        unsafe_allow_html=True,
    )
    if subtitle:
        st.markdown(f'<p class="ff-section-sub">{subtitle}</p>', unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────
# DATA LOADING
# ─────────────────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    base = os.path.dirname(__file__)
    orders = pd.read_csv(os.path.join(base, "data", "orders.csv"))
    timestamps = pd.read_csv(
        os.path.join(base, "data", "order_timestamps.csv"),
        parse_dates=["placed_at", "restaurant_accepted_at",
                     "prep_completed_at", "courier_arrived_at", "delivered_at"])
    support = pd.read_csv(os.path.join(base, "data", "customer_support.csv"))

    d = orders.merge(timestamps, on="order_id").merge(
        support[["order_id", "issue_category", "refund_amount"]],
        on="order_id", how="left")

    d["accept_delay"] = (d["restaurant_accepted_at"] - d["placed_at"]).dt.total_seconds() / 60
    d["prep_time"] = (d["prep_completed_at"] - d["restaurant_accepted_at"]).dt.total_seconds() / 60
    d["courier_wait"] = (d["courier_arrived_at"] - d["prep_completed_at"]).dt.total_seconds() / 60
    d["last_mile"] = (d["delivered_at"] - d["courier_arrived_at"]).dt.total_seconds() / 60
    d["total_time"] = (d["delivered_at"] - d["placed_at"]).dt.total_seconds() / 60
    d["has_ticket"] = d["issue_category"].notna()
    d["refund_amount"] = d["refund_amount"].fillna(0)
    d["hour"] = d["placed_at"].dt.hour
    d["weekday"] = d["placed_at"].dt.day_name()
    d["date"] = d["placed_at"].dt.date
    d["week"] = d["placed_at"].dt.isocalendar().week.astype(int)
    return d, support


df, support = load_data()


# ─────────────────────────────────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(
        '<div style="display:flex;align-items:center;gap:8px;margin-bottom:2px;">'
        f'<div style="width:8px;height:8px;border-radius:2px;background:{C["accent"]};"></div>'
        '<span style="font-weight:700;font-size:15px;color:%s;">FoodFlow</span>'
        '</div>' % C["text"],
        unsafe_allow_html=True,
    )
    st.caption("Network Analytics")
    st.divider()
    st.markdown(
        '<div style="font-size:11px;font-weight:600;letter-spacing:0.06em;'
        f'text-transform:uppercase;color:{C["subtext"]};margin-bottom:6px;">Filters</div>',
        unsafe_allow_html=True,
    )

    zones = st.multiselect(
        "City Zone",
        options=sorted(df["city_zone"].unique()),
        default=sorted(df["city_zone"].unique()))

    date_min = df["date"].min()
    date_max = df["date"].max()
    date_range = st.date_input(
        "Date Range", value=(date_min, date_max),
        min_value=date_min, max_value=date_max)

    sla_threshold = st.slider(
        "SLA Threshold (minutes)", 20, 90, 45,
        help="Orders exceeding this are flagged as SLA breaches")

    st.divider()
    st.markdown(
        '<div style="font-size:11px;font-weight:600;letter-spacing:0.06em;'
        f'text-transform:uppercase;color:{C["subtext"]};margin-bottom:6px;">Dataset</div>',
        unsafe_allow_html=True,
    )
    st.caption(f"Orders · **{len(df):,}**")
    st.caption(f"Support tickets · **{support.shape[0]:,}**")
    st.caption("Synthetic data — portfolio project")


# ─────────────────────────────────────────────────────────────────────────
# APPLY FILTERS
# ─────────────────────────────────────────────────────────────────────────
if len(date_range) == 2:
    mask = (
        df["city_zone"].isin(zones) &
        (df["date"] >= date_range[0]) &
        (df["date"] <= date_range[1])
    )
else:
    mask = df["city_zone"].isin(zones)

fdf = df[mask].copy()
fdf["sla_breach"] = fdf["total_time"] > sla_threshold


# ═══════════════════════════════════════════════════════════════════════
# HEADER
# ═══════════════════════════════════════════════════════════════════════
hcol1, hcol2 = st.columns([3, 1])
with hcol1:
    st.markdown('<div class="ff-eyebrow">Operations · Network Health</div>', unsafe_allow_html=True)
    st.markdown('<p class="ff-title">Food Delivery Network — Efficiency &amp; Defect Analysis</p>',
                unsafe_allow_html=True)
    st.markdown('<p class="ff-sub">End-to-end intelligence across orders, restaurants, couriers, and support</p>',
                unsafe_allow_html=True)
with hcol2:
    st.markdown(
        '<div style="display:flex;justify-content:flex-end;margin-top:14px;">'
        '<span class="ff-badge"><span class="ff-dot"></span>Live filters applied</span>'
        '</div>',
        unsafe_allow_html=True,
    )
st.divider()


# ═══════════════════════════════════════════════════════════════════════
# 1. EXECUTIVE KPIs
# ═══════════════════════════════════════════════════════════════════════
section("01", "Executive KPIs", "Real-time snapshot of platform health")

total_orders = len(fdf)
total_gmv = fdf["order_value"].sum()
avg_del_time = fdf["total_time"].mean()
sla_breach_pct = fdf["sla_breach"].mean() * 100
ticket_rate = fdf["has_ticket"].mean() * 100
total_refunds = fdf["refund_amount"].sum()

c1, c2, c3, c4, c5, c6 = st.columns(6)
c1.metric("Total Orders", f"{total_orders:,}")
c2.metric("Gross Revenue", f"₹{total_gmv/1e6:.2f}M")
c3.metric("Avg Delivery", f"{avg_del_time:.1f} min",
          delta=f"{avg_del_time - 55:.1f}m vs 55m target", delta_color="inverse")
c4.metric("SLA Breach Rate", f"{sla_breach_pct:.1f}%",
          delta=f"{sla_breach_pct - 20:.1f}% vs 20% target", delta_color="inverse")
c5.metric("Ticket Rate", f"{ticket_rate:.1f}%",
          delta=f"{ticket_rate - 15:.1f}% vs 15% target", delta_color="inverse")
c6.metric("Total Refunds", f"₹{total_refunds/1e3:.0f}K")

st.divider()


# ═══════════════════════════════════════════════════════════════════════
# 2. DELIVERY TIME ANALYSIS
# ═══════════════════════════════════════════════════════════════════════
section("02", "Delivery Time Analysis",
        "Distribution, hourly patterns, and weekly performance trends")

col1, col2 = st.columns([1.4, 1])

with col1:
    fig = px.histogram(
        fdf, x="total_time", nbins=60,
        color_discrete_sequence=[C["accent"]],
        labels={"total_time": "Total Delivery Time (min)"},
        title="Delivery Time Distribution")
    fig.add_vline(x=avg_del_time, line_dash="dash", line_color=C["good"],
                  annotation_text=f"Mean {avg_del_time:.0f}m", annotation_font_color=C["good"])
    fig.add_vline(x=sla_threshold, line_dash="dot", line_color=C["bad"],
                  annotation_text=f"SLA {sla_threshold}m", annotation_font_color=C["bad"])
    fig.update_traces(marker_line_width=0, opacity=0.85)
    st.plotly_chart(apply_layout(fig), use_container_width=True)

with col2:
    hourly = fdf.groupby("hour")["total_time"].mean().reset_index()
    fig = px.bar(
        hourly, x="hour", y="total_time", color="total_time",
        color_continuous_scale=GRAD_SCALE,
        labels={"hour": "Hour of Day", "total_time": "Avg Delivery (min)"},
        title="Avg Delivery Time by Hour")
    fig.update_coloraxes(showscale=False)
    fig.update_traces(marker_line_width=0)
    st.plotly_chart(apply_layout(fig), use_container_width=True)

weekly = fdf.groupby("week").agg(
    avg_delivery=("total_time", "mean"),
    orders=("order_id", "count"),
    sla_breaches=("sla_breach", "sum")
).reset_index()
weekly["breach_rate"] = weekly["sla_breaches"] / weekly["orders"] * 100

fig = make_subplots(specs=[[{"secondary_y": True}]])
fig.add_trace(go.Scatter(
    x=weekly["week"], y=weekly["avg_delivery"], name="Avg Delivery (min)",
    mode="lines+markers", line=dict(color=C["good"], width=2.5),
    marker=dict(size=5, color=C["good"])), secondary_y=False)
fig.add_trace(go.Bar(
    x=weekly["week"], y=weekly["orders"], name="Order Volume",
    opacity=0.22, marker_color=C["accent"]), secondary_y=True)
fig.update_layout(**{**LAYOUT, "height": 280,
                     "title": "Weekly Delivery Performance vs Order Volume",
                     "legend": dict(orientation="h", y=1.14, bgcolor="rgba(0,0,0,0)",
                                    bordercolor=C["border"], font=dict(color=C["subtext"]))})
fig.update_yaxes(title_text="Avg Time (min)", secondary_y=False,
                  gridcolor=C["border"], tickfont=dict(color=C["subtext"]))
fig.update_yaxes(title_text="Order Count", secondary_y=True,
                  gridcolor="rgba(0,0,0,0)", tickfont=dict(color=C["subtext"]))
st.plotly_chart(fig, use_container_width=True)

st.divider()


# ═══════════════════════════════════════════════════════════════════════
# 3. BOTTLENECK ANALYSIS
# ═══════════════════════════════════════════════════════════════════════
section("03", "Bottleneck Analysis", "Where does time get lost in the delivery funnel?")

col1, col2 = st.columns([1, 1.2])

with col1:
    stages = pd.DataFrame({
        "Stage": ["Accept Delay", "Prep Time", "Courier Wait", "Last Mile"],
        "Minutes": [fdf["accept_delay"].mean(), fdf["prep_time"].mean(),
                    fdf["courier_wait"].mean(), fdf["last_mile"].mean()],
        "Color": [C["good"], C["accent"], C["neutral"], C["warn"]]
    })
    fig = go.Figure(go.Bar(
        x=stages["Minutes"], y=stages["Stage"], orientation="h",
        marker_color=stages["Color"].tolist(),
        text=stages["Minutes"].round(1).astype(str) + " min",
        textposition="outside", textfont=dict(color=C["subtext"])
    ))
    apply_layout(fig, 300, title="Avg Time per Delivery Stage", xaxis_title="Minutes")
    st.plotly_chart(fig, use_container_width=True)

with col2:
    zone_stages = fdf.groupby("city_zone").agg(
        accept=("accept_delay", "mean"), prep=("prep_time", "mean"),
        wait=("courier_wait", "mean"), mile=("last_mile", "mean")
    ).reset_index()
    zm = zone_stages.melt("city_zone", var_name="Stage", value_name="Minutes")
    zm["Stage"] = zm["Stage"].map(
        {"accept": "Accept", "prep": "Prep", "wait": "Courier Wait", "mile": "Last Mile"})
    fig = px.bar(zm, x="city_zone", y="Minutes", color="Stage", barmode="stack",
                 color_discrete_sequence=[C["good"], C["accent"], C["neutral"], C["warn"]],
                 labels={"city_zone": "Zone"}, title="Delivery Stage Breakdown by Zone")
    fig.update_traces(marker_line_width=0)
    st.plotly_chart(apply_layout(fig, 300), use_container_width=True)

heatmap_data = fdf.groupby(["weekday", "hour"])["sla_breach"].mean().reset_index()
day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
heatmap_pivot = (heatmap_data.pivot(index="weekday", columns="hour", values="sla_breach")
                 .reindex(day_order))
fig = px.imshow(heatmap_pivot, color_continuous_scale=GRAD_SCALE,
                 labels=dict(x="Hour of Day", y="", color="Breach Rate"),
                 title="SLA Breach Rate — Hour × Day Heatmap", aspect="auto")
apply_layout(fig, 280)
st.plotly_chart(fig, use_container_width=True)

st.divider()


# ═══════════════════════════════════════════════════════════════════════
# 4. RESTAURANT PERFORMANCE
# ═══════════════════════════════════════════════════════════════════════
section("04", "Restaurant Performance", "Acceptance speed, prep efficiency, and revenue contribution")

rest_stats = fdf.groupby("restaurant_id").agg(
    orders=("order_id", "count"), avg_accept=("accept_delay", "mean"),
    avg_prep=("prep_time", "mean"), avg_order_val=("order_value", "mean"),
    total_gmv=("order_value", "sum"), ticket_rate=("has_ticket", "mean"),
    total_refunds=("refund_amount", "sum"),
).reset_index()

col1, col2 = st.columns([1.3, 1])

with col1:
    top20 = rest_stats.nlargest(20, "total_gmv")
    fig = px.bar(top20, x="restaurant_id", y="total_gmv", color="ticket_rate",
                 color_continuous_scale=GRAD_SCALE,
                 labels={"total_gmv": "Total Revenue (₹)", "ticket_rate": "Ticket Rate",
                         "restaurant_id": "Restaurant"},
                 title="Top 20 Restaurants by Revenue (colour = Ticket Rate)")
    fig.update_traces(marker_line_width=0)
    fig.update_coloraxes(colorbar_title="Ticket Rate")
    st.plotly_chart(apply_layout(fig), use_container_width=True)

with col2:
    fig = px.scatter(rest_stats[rest_stats["orders"] >= 30], x="avg_prep", y="ticket_rate",
                      size="total_gmv", color="avg_accept", color_continuous_scale=GRAD_SCALE,
                      labels={"avg_prep": "Avg Prep Time (min)", "ticket_rate": "Support Ticket Rate",
                              "avg_accept": "Accept Delay"},
                      title="Prep Time vs Ticket Rate (bubble = GMV)",
                      hover_data=["restaurant_id", "orders"])
    st.plotly_chart(apply_layout(fig), use_container_width=True)

fig = px.box(fdf, x="city_zone", y="prep_time", color="city_zone",
             color_discrete_sequence=PALETTE,
             labels={"city_zone": "Zone", "prep_time": "Prep Time (min)"},
             title="Prep Time Distribution by Zone")
fig.update_traces(boxmean="sd")
apply_layout(fig, 300, showlegend=False)
st.plotly_chart(fig, use_container_width=True)

st.divider()


# ═══════════════════════════════════════════════════════════════════════
# 5. DEFECT & REFUND ANALYSIS
# ═══════════════════════════════════════════════════════════════════════
section("05", "Defect & Refund Analysis", "Customer complaints, refund leakage, and issue category trends")

col1, col2 = st.columns([1, 1.2])

with col1:
    issue_counts = support["issue_category"].value_counts().reset_index()
    fig = px.pie(issue_counts, names="issue_category", values="count", hole=0.55,
                 color_discrete_sequence=PALETTE, title="Support Ticket Distribution by Issue")
    apply_layout(fig, 360)
    fig.update_layout(legend=dict(orientation="v", font=dict(color=C["subtext"])))
    st.plotly_chart(fig, use_container_width=True)

with col2:
    refund_by_issue = (support.groupby("issue_category")
                        .agg(total_refund=("refund_amount", "sum"),
                             avg_refund=("refund_amount", "mean"),
                             tickets=("ticket_id", "count"))
                        .reset_index().sort_values("total_refund", ascending=True))
    fig = go.Figure(go.Bar(
        y=refund_by_issue["issue_category"], x=refund_by_issue["total_refund"],
        orientation="h", marker_color=C["accent"],
        text=refund_by_issue["total_refund"].apply(lambda v: f"₹{v/1000:.1f}K"),
        textposition="outside", textfont=dict(color=C["subtext"])
    ))
    apply_layout(fig, 360, title="Total Refund Amount by Issue Category", xaxis_title="₹ Refunded")
    st.plotly_chart(fig, use_container_width=True)

ticket_heat = fdf.groupby(["city_zone", "hour"])["has_ticket"].mean().reset_index()
ticket_pivot = ticket_heat.pivot(index="city_zone", columns="hour", values="has_ticket")
fig = px.imshow(ticket_pivot, color_continuous_scale=GRAD_SCALE,
                 labels=dict(x="Hour", y="Zone", color="Ticket Rate"),
                 title="Ticket Rate Heatmap — Zone × Hour", aspect="auto")
apply_layout(fig, 260)
st.plotly_chart(fig, use_container_width=True)

st.divider()


# ═══════════════════════════════════════════════════════════════════════
# 6. COURIER PERFORMANCE
# ═══════════════════════════════════════════════════════════════════════
section("06", "Courier Performance", "Delivery speed, distance handling, and SLA compliance by rider")

courier_stats = fdf.groupby("courier_id").agg(
    orders=("order_id", "count"), avg_last_mile=("last_mile", "mean"),
    avg_total=("total_time", "mean"), sla_breach_rate=("sla_breach", "mean"),
    avg_distance=("customer_distance_km", "mean"), revenue_handled=("order_value", "sum"),
).reset_index()

active = courier_stats[courier_stats["orders"] >= 10]

col1, col2 = st.columns(2)

with col1:
    fig = px.histogram(active, x="avg_last_mile", nbins=40,
                        color_discrete_sequence=[C["good"]],
                        labels={"avg_last_mile": "Avg Last-Mile Time (min)"},
                        title="Courier Last-Mile Time Distribution")
    fig.add_vline(x=active["avg_last_mile"].mean(), line_dash="dash", line_color=C["warn"],
                  annotation_text="Mean", annotation_font_color=C["warn"])
    fig.update_traces(marker_line_width=0, opacity=0.85)
    st.plotly_chart(apply_layout(fig), use_container_width=True)

with col2:
    fig = px.scatter(active, x="avg_distance", y="avg_last_mile", color="sla_breach_rate",
                      color_continuous_scale=GRAD_SCALE, size="orders",
                      labels={"avg_distance": "Avg Distance (km)", "avg_last_mile": "Avg Last-Mile (min)",
                              "sla_breach_rate": "SLA Breach Rate"},
                      title="Distance vs Last-Mile Time (bubble = order count)")
    st.plotly_chart(apply_layout(fig), use_container_width=True)

col1, col2 = st.columns(2)

with col1:
    st.markdown(f'<span style="color:{C["good"]};font-weight:600;font-size:13px;">▲ Top 10 Fastest Couriers</span>',
                 unsafe_allow_html=True)
    top_c = (active.nsmallest(10, "avg_last_mile")
             [["courier_id", "orders", "avg_last_mile", "sla_breach_rate"]].copy())
    top_c.columns = ["Courier", "Orders", "Avg Last-Mile (min)", "SLA Breach Rate"]
    top_c["Avg Last-Mile (min)"] = top_c["Avg Last-Mile (min)"].round(1)
    top_c["SLA Breach Rate"] = (top_c["SLA Breach Rate"] * 100).round(1).astype(str) + "%"
    st.dataframe(top_c, use_container_width=True, hide_index=True)

with col2:
    st.markdown(f'<span style="color:{C["bad"]};font-weight:600;font-size:13px;">▼ Top 10 Highest SLA Breach Couriers</span>',
                 unsafe_allow_html=True)
    bot_c = (active.nlargest(10, "sla_breach_rate")
             [["courier_id", "orders", "avg_last_mile", "sla_breach_rate"]].copy())
    bot_c.columns = ["Courier", "Orders", "Avg Last-Mile (min)", "SLA Breach Rate"]
    bot_c["Avg Last-Mile (min)"] = bot_c["Avg Last-Mile (min)"].round(1)
    bot_c["SLA Breach Rate"] = (bot_c["SLA Breach Rate"] * 100).round(1).astype(str) + "%"
    st.dataframe(bot_c, use_container_width=True, hide_index=True)

st.divider()


# ═══════════════════════════════════════════════════════════════════════
# 7. REVENUE INTELLIGENCE
# ═══════════════════════════════════════════════════════════════════════
section("07", "Revenue Intelligence", "Order value distribution, zone revenue share, and refund leakage")

col1, col2, col3 = st.columns(3)

with col1:
    zone_rev = fdf.groupby("city_zone")["order_value"].sum().reset_index()
    fig = px.pie(zone_rev, names="city_zone", values="order_value", hole=0.5,
                 color_discrete_sequence=PALETTE, title="Revenue by Zone")
    apply_layout(fig, 300)
    st.plotly_chart(fig, use_container_width=True)

with col2:
    fig = px.violin(fdf, x="city_zone", y="order_value", color="city_zone", box=True,
                     color_discrete_sequence=PALETTE,
                     labels={"city_zone": "Zone", "order_value": "Order Value (₹)"},
                     title="Order Value Distribution by Zone")
    apply_layout(fig, 300, showlegend=False)
    st.plotly_chart(fig, use_container_width=True)

with col3:
    zone_refund = fdf.groupby("city_zone").agg(
        gmv=("order_value", "sum"), refunds=("refund_amount", "sum")).reset_index()
    zone_refund["refund_pct"] = zone_refund["refunds"] / zone_refund["gmv"] * 100
    fig = px.bar(zone_refund, x="city_zone", y="refund_pct", color="refund_pct",
                 color_continuous_scale=GRAD_SCALE,
                 labels={"refund_pct": "Refund % of GMV", "city_zone": "Zone"},
                 title="Refund Leakage (% of GMV) by Zone", text_auto=".2f")
    fig.update_coloraxes(showscale=False)
    fig.update_traces(marker_line_width=0, textfont=dict(color=C["subtext"]))
    apply_layout(fig, 300)
    st.plotly_chart(fig, use_container_width=True)

st.divider()
st.caption(
    "FoodFlow Network Analytics  ·  10,000 synthetic orders  ·  "
    "Portfolio Project  ·  Built with Streamlit + Plotly"
)
import streamlit as st
import pandas as pd
import plotly.express as px
from data.mock_data import (
    DAILY_METRICS, BOOKING_ALERTS, REGION_CATEGORY_SALES,
    STOREFRONT_ELEMENT_DETAILS, ETHNICITY_SCALES,
)
from components.ethnicity_filter import render_ethnicity_filter, get_scale
from data.db import query_df

st.set_page_config(page_title="Booking Tracker", layout="wide")

# ─── Ethnicity filter ─────────────────────────────────────────────────────────
st.title("Real-time Booking Tracker")
ethnicity = render_ethnicity_filter()
scale = get_scale(ethnicity)

# ─── KPI cards (last 30 days vs prior 30 days) ────────────────────────────────
df_metrics = pd.DataFrame(DAILY_METRICS)
df_metrics["date"] = pd.to_datetime(df_metrics["date"])
df_metrics = df_metrics.sort_values("date")
end_date   = df_metrics["date"].max()
cw_start   = end_date - pd.Timedelta(days=29)
pw_start   = end_date - pd.Timedelta(days=59)
pw_end     = end_date - pd.Timedelta(days=30)

cw = df_metrics[df_metrics["date"] >= cw_start]
pw = df_metrics[(df_metrics["date"] >= pw_start) & (df_metrics["date"] <= pw_end)]

def kpi_delta(cw_val, pw_val):
    if pw_val == 0:
        return 0.0
    return round((cw_val - pw_val) / pw_val * 100, 1)

impressions_cw = round(cw["impressions"].sum() * scale["volume"])
impressions_pw = round(pw["impressions"].sum() * scale["volume"])
ctr_cw = round(cw["ctr"].mean() * scale["ctr"], 2)
ctr_pw = round(pw["ctr"].mean() * scale["ctr"], 2)
cvr_cw = round(cw["cvr"].mean() * scale["cvr"], 2)
cvr_pw = round(pw["cvr"].mean() * scale["cvr"], 2)
rev_cw = round(cw["revenue"].sum() * scale["revenue"])
rev_pw = round(pw["revenue"].sum() * scale["revenue"])

col1, col2, col3, col4 = st.columns(4)
col1.metric("Impressions",    f"{impressions_cw:,}",   delta=f"{kpi_delta(impressions_cw, impressions_pw):+.1f}%")
col2.metric("Avg CTR",        f"{ctr_cw:.2f}%",        delta=f"{kpi_delta(ctr_cw, ctr_pw):+.1f}%")
col3.metric("Avg CVR",        f"{cvr_cw:.2f}%",        delta=f"{kpi_delta(cvr_cw, cvr_pw):+.1f}%")
col4.metric("Total Revenue",  f"${rev_cw:,}",          delta=f"{kpi_delta(rev_cw, rev_pw):+.1f}%")

st.divider()

# ─── Alerts ───────────────────────────────────────────────────────────────────
st.subheader("Booking Alerts")

alerts = BOOKING_ALERTS
if ethnicity != "Total":
    alerts = [a for a in alerts if a["ethnicity"] == ethnicity]

severity_order = {"critical": 0, "warning": 1, "normal": 2}
alerts_sorted = sorted(alerts, key=lambda a: severity_order[a["severity"]])

SEVERITY_COLOR = {"critical": "🔴", "warning": "🟡", "normal": "🟢"}

for alert in alerts_sorted:
    icon  = SEVERITY_COLOR[alert["severity"]]
    pct   = alert["bookingChange"]
    pct_str = f"{pct:+.1f}%"
    header = (
        f"{icon} **[{alert['severity'].upper()}]** "
        f"{alert['region']} · {alert['ethnicity']} · {alert['category']} — "
        f"Booking {pct_str}  |  {alert['currentBookings']:,} vs {alert['previousBookings']:,}  |  {alert['timestamp']}"
    )
    with st.expander(header, expanded=False):
        st.markdown("#### Investigate")

        # Element table
        elements = [
            e for e in STOREFRONT_ELEMENT_DETAILS
            if e["region"] == alert["region"] and e["ethnicity"] == alert["ethnicity"]
        ]
        if elements:
            df_el = pd.DataFrame(elements)[
                ["elementType", "elementName", "impressions", "clicks", "ctr", "ctrChange", "bookings", "bookingChange"]
            ].rename(columns={
                "elementType": "Type", "elementName": "Element",
                "impressions": "Impressions", "clicks": "Clicks",
                "ctr": "CTR%", "ctrChange": "CTR Δ%",
                "bookings": "Bookings", "bookingChange": "Booking Δ%",
            })
            st.dataframe(df_el, use_container_width=True, hide_index=True)
        else:
            st.info("No element detail data for this alert.")

        # Category sales bar chart — current alert region
        region_sales = [
            r for r in REGION_CATEGORY_SALES
            if r["region"] == alert["region"] and r["ethnicity"] == alert["ethnicity"]
        ]
        if region_sales:
            df_rs = pd.DataFrame(region_sales)
            fig = px.bar(
                df_rs, x="bookingChange", y="category", orientation="h",
                color="bookingChange",
                color_continuous_scale=["#d32f2f", "#ffc107", "#388e3c"],
                title=f"Category Booking Δ% — {alert['region']} ({alert['ethnicity']})",
                labels={"bookingChange": "Booking Δ%", "category": "Category"},
            )
            fig.update_layout(coloraxis_showscale=False, height=300)
            st.plotly_chart(fig, use_container_width=True)

        # Category sales bar chart — same category across all regions
        cat_across = [
            r for r in REGION_CATEGORY_SALES
            if r["category"] == alert["category"] and r["ethnicity"] == alert["ethnicity"]
        ]
        if cat_across:
            df_ca = pd.DataFrame(cat_across)
            fig2 = px.bar(
                df_ca, x="bookingChange", y="region", orientation="h",
                color="bookingChange",
                color_continuous_scale=["#d32f2f", "#ffc107", "#388e3c"],
                title=f"{alert['category']} Booking Δ% Across Regions ({alert['ethnicity']})",
                labels={"bookingChange": "Booking Δ%", "region": "Region"},
            )
            fig2.update_layout(coloraxis_showscale=False, height=260)
            st.plotly_chart(fig2, use_container_width=True)

# ─── Live Data Demo ───────────────────────────────────────────────────────────
st.divider()
st.subheader("Live Data — Real Orders (metrics.order_product)")
st.caption("Data pulled live from DuckDB on every page load. Cached 5 min.")

# Build WHERE clause from current ethnicity selection
eth_filter = ""
if ethnicity != "Total":
    eth_filter = f"AND ethnicity_user = '{ethnicity}'"

# ── KPI: last 30 days orders + revenue ────────────────────────────────────────
df_kpi = query_df(f"""
    SELECT
        COUNT(DISTINCT order_id)          AS total_orders,
        ROUND(SUM(sub_total), 0)          AS total_revenue,
        COUNT(DISTINCT buyer_id)          AS unique_buyers
    FROM metrics.order_product
    WHERE order_day >= CURRENT_DATE - INTERVAL 30 DAY
      {eth_filter}
""")

lc1, lc2, lc3 = st.columns(3)
lc1.metric("Orders (30d)",       f"{int(df_kpi['total_orders'].iloc[0]):,}")
lc2.metric("Revenue (30d)",      f"${int(df_kpi['total_revenue'].iloc[0]):,}")
lc3.metric("Unique Buyers (30d)",f"{int(df_kpi['unique_buyers'].iloc[0]):,}")

# ── Chart: daily orders last 30 days ─────────────────────────────────────────
df_daily = query_df(f"""
    SELECT
        order_day,
        COUNT(DISTINCT order_id) AS orders,
        ROUND(SUM(sub_total), 0) AS revenue
    FROM metrics.order_product
    WHERE order_day >= CURRENT_DATE - INTERVAL 30 DAY
      {eth_filter}
    GROUP BY order_day
    ORDER BY order_day
""")

if not df_daily.empty:
    fig_live = px.line(
        df_daily, x="order_day", y=["orders", "revenue"],
        markers=True,
        title="Daily Orders & Revenue — Last 30 Days (Live)",
        labels={"value": "", "order_day": "", "variable": ""},
        color_discrete_map={"orders": "#2e7d32", "revenue": "#1565c0"},
    )
    fig_live.update_layout(height=320, legend_title="")
    st.plotly_chart(fig_live, use_container_width=True)

# ── Table: orders by region ───────────────────────────────────────────────────
st.markdown("#### Orders by Region (Last 30 Days)")
df_region = query_df(f"""
    SELECT
        sales_region_title                AS region,
        COUNT(DISTINCT order_id)          AS orders,
        ROUND(SUM(sub_total), 0)          AS revenue,
        COUNT(DISTINCT buyer_id)          AS buyers
    FROM metrics.order_product
    WHERE order_day >= CURRENT_DATE - INTERVAL 30 DAY
      AND sales_region_title IS NOT NULL
      {eth_filter}
    GROUP BY sales_region_title
    ORDER BY orders DESC
""")
st.dataframe(df_region, use_container_width=True, hide_index=True)

# ── Table: orders by category ─────────────────────────────────────────────────
st.markdown("#### Orders by Category (Last 30 Days)")
df_cat = query_df(f"""
    SELECT
        parent_category                   AS category,
        COUNT(DISTINCT order_id)          AS orders,
        ROUND(SUM(sub_total), 0)          AS revenue
    FROM metrics.order_product
    WHERE order_day >= CURRENT_DATE - INTERVAL 30 DAY
      AND parent_category IS NOT NULL
      {eth_filter}
    GROUP BY parent_category
    ORDER BY orders DESC
    LIMIT 15
""")
st.dataframe(df_cat, use_container_width=True, hide_index=True)

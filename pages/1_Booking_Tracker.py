import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

from components.ethnicity_filter import render_ethnicity_filter, get_scale
from data.mock_data import (
    GROCERY_BOOKING_BY_REGION,
    GROCERY_BOOKING_BY_DIVISION,
    GM_BY_REGION,
    BOOKING_IMPACT_EVENTS,
    HOURLY_BOOKING_DATA,
    ETHNICITY_SCALES,
)

st.set_page_config(page_title="Real-time Booking Tracker", layout="wide")

st.title("Real-time Booking Tracker")
st.caption("Live hourly view · All regions")

ethnicity = render_ethnicity_filter()
scale = get_scale(ethnicity)

# ─── Ethnicity-scale helpers ──────────────────────────────────────────────────
_GM_NUDGE = {"Chinese": 0.0, "Korean": 0.2, "Vietnamese": -0.3, "Japanese": 0.4, "Filipino": -0.1, "Indian": -0.5, "Total": 0.0}

def _scale_row_region(row: dict) -> dict:
    gm_nudge = _GM_NUDGE.get(ethnicity, 0.0)
    return {
        **row,
        "today":    int(row["today"]    * scale["volume"]),
        "lastWeek": int(row["lastWeek"] * scale["volume"]),
        "todayGM":  round(row["todayGM"] + gm_nudge, 1),
        "lwGM":     round(row["lwGM"]    + gm_nudge, 1),
    }

def _scale_row_gm(row: dict) -> dict:
    gm_nudge = _GM_NUDGE.get(ethnicity, 0.0)
    return {**row, "todayGM": round(row["todayGM"] + gm_nudge, 1), "targetGM": round(row["targetGM"] + gm_nudge, 1)}

# ─── Three summary tables ─────────────────────────────────────────────────────
col_r, col_d, col_gm = st.columns(3)

with col_r:
    st.markdown("**Grocery Booking by Region**")
    rows = [_scale_row_region(r) for r in GROCERY_BOOKING_BY_REGION]
    df_r = pd.DataFrame(rows)
    df_r["WoW%"] = df_r["wow"].apply(lambda v: f"{'▲' if v > 0 else '▼'} {abs(v):.1f}%")
    df_r["Today ($)"] = df_r["today"].apply(lambda v: f"${v:,.0f}")
    df_r["LW ($)"] = df_r["lastWeek"].apply(lambda v: f"${v:,.0f}")
    df_r["Today GM%"] = df_r["todayGM"].apply(lambda v: f"{v:.1f}%")
    df_r["LW GM%"] = df_r["lwGM"].apply(lambda v: f"{v:.1f}%")
    st.dataframe(
        df_r[["region", "Today GM%", "LW GM%", "Today ($)", "LW ($)", "WoW%"]].rename(columns={"region": "Region"}),
        hide_index=True, use_container_width=True, height=320,
    )

with col_d:
    st.markdown("**Grocery Booking by Division**")
    rows_d = [_scale_row_region(r) for r in GROCERY_BOOKING_BY_DIVISION]
    df_d = pd.DataFrame(rows_d)
    df_d["WoW%"] = df_d["wow"].apply(lambda v: f"{'▲' if v > 0 else '▼'} {abs(v):.1f}%")
    df_d["Today ($)"] = df_d["today"].apply(lambda v: f"${v:,.0f}")
    df_d["LW ($)"] = df_d["lastWeek"].apply(lambda v: f"${v:,.0f}")
    df_d["Today GM%"] = df_d["todayGM"].apply(lambda v: f"{v:.1f}%")
    df_d["LW GM%"] = df_d["lwGM"].apply(lambda v: f"{v:.1f}%")
    st.dataframe(
        df_d[["division", "Today GM%", "LW GM%", "Today ($)", "LW ($)", "WoW%"]].rename(columns={"division": "Division"}),
        hide_index=True, use_container_width=True, height=320,
    )

with col_gm:
    st.markdown("**Today's GM% by Region**")
    rows_gm = [_scale_row_gm(r) for r in GM_BY_REGION]
    df_gm = pd.DataFrame(rows_gm)
    df_gm["Today GM%"] = df_gm["todayGM"].apply(lambda v: f"{v:.1f}%")
    df_gm["Target GM%"] = df_gm["targetGM"].apply(lambda v: f"{v:.1f}%")
    df_gm["Variance"] = df_gm["variance"].apply(lambda v: f"{'▲' if v > 0 else '▼'} {abs(v):.1f}pp" if v != 0 else "—")
    st.dataframe(
        df_gm[["region", "Today GM%", "Target GM%", "Variance"]].rename(columns={"region": "Region"}),
        hide_index=True, use_container_width=True, height=320,
    )

# ─── Booking Impact Events ────────────────────────────────────────────────────
st.divider()

current_hour = datetime.now().hour

def _parse_hour(time_str: str) -> int:
    try:
        t = datetime.strptime(time_str.replace(" AM", "AM").replace(" PM", "PM"), "%I:%M%p")
        return t.hour
    except Exception:
        return 0

def _event_visible(evt: dict) -> bool:
    if ethnicity == "Total":
        return True
    return evt["ethnicity"] in ("All", ethnicity)

visible_events = [e for e in BOOKING_IMPACT_EVENTS if _event_visible(e)]

_IMPACT_COLORS = {"high": "#d32f2f", "medium": "#f57c00", "low": "#388e3c"}
_TYPE_ICONS = {
    "email": "📧", "app-push": "📱", "lightning-deal": "⚡",
    "promotion": "🏷️", "storefront-update": "🏪", "social-media": "📣", "holiday": "🎉",
}

with st.expander(f"Booking Impact Factors — Today ({len(visible_events)} events)", expanded=False):
    if not visible_events:
        st.info("No events for this ethnicity filter.")
    else:
        for evt in visible_events:
            evt_hour = _parse_hour(evt["time"])
            is_past = evt_hour <= current_hour
            icon = _TYPE_ICONS.get(evt["type"], "•")
            impact_color = _IMPACT_COLORS.get(evt["impact"], "#666")
            opacity = 1.0 if is_past else 0.5

            cols = st.columns([1, 5, 2])
            with cols[0]:
                st.markdown(f"<span style='opacity:{opacity}'>{icon} **{evt['time']}**</span>", unsafe_allow_html=True)
            with cols[1]:
                st.markdown(
                    f"<span style='opacity:{opacity}'>**{evt['title']}** — {evt['description']}</span>",
                    unsafe_allow_html=True,
                )
                st.caption(f"Expected: {evt['expectedEffect']}")
            with cols[2]:
                badge_text = evt["impact"].upper()
                st.markdown(
                    f"<span style='background:{impact_color};color:white;padding:2px 8px;border-radius:4px;font-size:12px;opacity:{opacity}'>{badge_text}</span>",
                    unsafe_allow_html=True,
                )

# ─── Hourly Booking Charts ────────────────────────────────────────────────────
st.divider()
st.subheader("Hourly Booking — Today by Region")

hours = list(range(24))
hour_labels = [f"{h}:00" for h in hours]

region_rows = HOURLY_BOOKING_DATA
n_regions = len(region_rows)
cols_per_row = 4
rows_needed = (n_regions + cols_per_row - 1) // cols_per_row

for row_idx in range(rows_needed):
    cols = st.columns(cols_per_row)
    for col_idx in range(cols_per_row):
        reg_idx = row_idx * cols_per_row + col_idx
        if reg_idx >= n_regions:
            break
        reg = region_rows[reg_idx]
        scaled_hours = [int(v * scale["volume"]) for v in reg["hours"]]
        df_h = pd.DataFrame({"hour": hour_labels, "booking": scaled_hours})
        fig = px.line(
            df_h, x="hour", y="booking",
            title=reg["region"],
            markers=False,
            color_discrete_sequence=["#1565c0"],
        )
        fig.update_layout(
            height=200, margin=dict(l=0, r=0, t=30, b=0),
            xaxis=dict(tickmode="array", tickvals=hour_labels[::4], ticktext=[f"{h}h" for h in range(0, 24, 4)], title=""),
            yaxis_title="$",
            showlegend=False,
        )
        # Peak bands: lunch 11-14 (amber), evening 17-20 (blue)
        fig.add_vrect(x0="11:00", x1="14:00", fillcolor="orange", opacity=0.08, line_width=0)
        fig.add_vrect(x0="17:00", x1="20:00", fillcolor="blue",   opacity=0.06, line_width=0)
        cols[col_idx].plotly_chart(fig, use_container_width=True)

# ─── Cumulative Booking Charts ────────────────────────────────────────────────
st.subheader("Cumulative Booking — Today by Region")

cols2 = []
rows_needed2 = (n_regions + cols_per_row - 1) // cols_per_row
for row_idx in range(rows_needed2):
    c = st.columns(cols_per_row)
    for col_idx in range(cols_per_row):
        reg_idx = row_idx * cols_per_row + col_idx
        if reg_idx >= n_regions:
            break
        reg = region_rows[reg_idx]
        scaled_hours = [int(v * scale["volume"]) for v in reg["hours"]]
        cumulative = []
        acc = 0
        for v in scaled_hours:
            acc += v
            cumulative.append(acc)
        df_c = pd.DataFrame({"hour": hour_labels, "cumulative": cumulative})
        fig_c = px.area(
            df_c, x="hour", y="cumulative",
            title=f"{reg['region']} (Cumul.)",
            color_discrete_sequence=["#2e7d32"],
        )
        fig_c.update_layout(
            height=200, margin=dict(l=0, r=0, t=30, b=0),
            xaxis=dict(tickmode="array", tickvals=hour_labels[::4], ticktext=[f"{h}h" for h in range(0, 24, 4)], title=""),
            yaxis_title="$",
            showlegend=False,
        )
        fig_c.add_vrect(x0="11:00", x1="14:00", fillcolor="orange", opacity=0.08, line_width=0)
        fig_c.add_vrect(x0="17:00", x1="20:00", fillcolor="blue",   opacity=0.06, line_width=0)
        c[col_idx].plotly_chart(fig_c, use_container_width=True)

# ─── Live Data Demo ───────────────────────────────────────────────────────────
st.divider()
st.subheader("Live Data — Real Orders (metrics.order_product)")
st.caption("Data pulled live from DuckDB on every page load. Cached 5 min.")

try:
    from data.db import query_df

    eth_filter = ""
    if ethnicity != "Total":
        eth_filter = f"AND ethnicity_user = '{ethnicity}'"

    df_kpi = query_df(f"""
        SELECT
            COUNT(DISTINCT order_id)   AS total_orders,
            ROUND(SUM(sub_total), 0)   AS total_revenue,
            COUNT(DISTINCT buyer_id)   AS unique_buyers
        FROM metrics.order_product
        WHERE order_day >= CURRENT_DATE - INTERVAL 30 DAY
          {eth_filter}
    """)

    lc1, lc2, lc3 = st.columns(3)
    lc1.metric("Orders (30d)",        f"{int(df_kpi['total_orders'].iloc[0]):,}")
    lc2.metric("Revenue (30d)",       f"${int(df_kpi['total_revenue'].iloc[0]):,}")
    lc3.metric("Unique Buyers (30d)", f"{int(df_kpi['unique_buyers'].iloc[0]):,}")

    df_daily = query_df(f"""
        SELECT
            order_day,
            COUNT(DISTINCT order_id) AS orders,
            ROUND(SUM(sub_total), 0) AS revenue
        FROM metrics.order_product
        WHERE order_day >= CURRENT_DATE - INTERVAL 30 DAY
          {eth_filter}
        GROUP BY order_day ORDER BY order_day
    """)
    if not df_daily.empty:
        fig_live = px.line(
            df_daily, x="order_day", y=["orders", "revenue"],
            markers=True, title="Daily Orders & Revenue — Last 30 Days (Live)",
            labels={"value": "", "order_day": "", "variable": ""},
            color_discrete_map={"orders": "#2e7d32", "revenue": "#1565c0"},
        )
        fig_live.update_layout(height=320, legend_title="")
        st.plotly_chart(fig_live, use_container_width=True)

except Exception as e:
    st.info(f"Live data unavailable: {e}")

import math
from datetime import date, timedelta

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

from components.ethnicity_filter import render_ethnicity_filter, get_scale
from data.mock_data import (
    WEEKLY_REVIEW_DATA,
    WEEKLY_REGIONAL_REVENUE,
    WEEKLY_REGIONAL_CATEGORIES,
    WEEKLY_REGIONAL_USERS,
    WEEKLY_REGIONAL_USER_CATEGORIES,
    WEEKLY_DAILY_BOOKING_TREND,
    WEEKLY_DAILY_REVENUE_TREND,
    WEEKLY_DAILY_ACTIVE_USERS_TREND,
    WEEKLY_DAILY_NEW_USERS_TREND,
    TRAFFIC_CHANNEL_DATA,
    STOREFRONT_BREAKDOWN_DATA,
    ACTIVE_USER_DRILLDOWN,
)

st.set_page_config(page_title="Weekly Business Review", layout="wide")

# ─── BASE_SUNDAY & week multiplier ────────────────────────────────────────────
BASE_SUNDAY = date(2026, 5, 11)

def _week_multiplier(week_idx: int, slot: int) -> float:
    x = math.sin(week_idx * 7 + slot + 1) * 10000
    frac = x - math.floor(x)
    return 0.9 + frac * 0.2

def _snap_sunday(d: date) -> date:
    days_since_sunday = (d.weekday() + 1) % 7
    return d - timedelta(days=days_since_sunday)

def _last_completed_sunday() -> date:
    """Most recent Sunday that started a week whose Saturday has already passed."""
    today = date.today()
    days_since_sunday = (today.weekday() + 1) % 7
    last_sunday = today - timedelta(days=days_since_sunday)
    # Week ending = last_sunday + 6; complete only if that Saturday <= today
    if last_sunday + timedelta(days=6) <= today:
        return last_sunday
    return last_sunday - timedelta(days=7)

# ─── Week picker ──────────────────────────────────────────────────────────────
st.title("Weekly Business Review")

if "wr_week_start" not in st.session_state:
    st.session_state.wr_week_start = _last_completed_sunday()

col_w1, col_w2, col_w3 = st.columns([2, 2, 4])
with col_w1:
    raw_start = st.date_input("Week Start (Sunday)", value=st.session_state.wr_week_start)
    snapped = _snap_sunday(raw_start)
    if snapped != st.session_state.wr_week_start:
        st.session_state.wr_week_start = snapped
        st.rerun()
    week_start = st.session_state.wr_week_start
    week_end   = week_start + timedelta(days=6)
with col_w2:
    st.date_input("Week End", value=week_end, disabled=True)
with col_w3:
    st.caption(f"Week of {week_start.strftime('%b %d')} – {week_end.strftime('%b %d, %Y')}")

week_idx = (BASE_SUNDAY - week_start).days // 7

ethnicity = render_ethnicity_filter(label_overrides={"Total": "Company"})
scale = get_scale(ethnicity)

# ─── KPI state ────────────────────────────────────────────────────────────────
if "wr_active_kpi" not in st.session_state:
    st.session_state.wr_active_kpi = None   # "bookings" | "revenue"
if "wr_user_panel" not in st.session_state:
    st.session_state.wr_user_panel = None   # "active" | "new"
if "wr_user_sub" not in st.session_state:
    st.session_state.wr_user_sub = "all"    # all / active / dormant / new
if "wr_breakdown_tab" not in st.session_state:
    st.session_state.wr_breakdown_tab = "channel"  # channel | storefront
if "wr_expanded_region" not in st.session_state:
    st.session_state.wr_expanded_region = None
if "wr_expanded_user_region" not in st.session_state:
    st.session_state.wr_expanded_user_region = None
if "wr_expanded_channel_row" not in st.session_state:
    st.session_state.wr_expanded_channel_row = None
if "wr_expanded_cat_key" not in st.session_state:
    st.session_state.wr_expanded_cat_key = None

# ─── KPI calculations ─────────────────────────────────────────────────────────

def _wow(cw, pw):
    return round((cw - pw) / pw * 100, 1) if pw else 0.0

# ── Live data (DuckDB) ────────────────────────────────────────────────────────
_ETHNICITY_TO_DB = {
    "Total": "Company", "Company": "Company",
    "Chinese": "Chinese", "Korean": "Korean", "Vietnamese": "Vietnamese",
    "Japanese": "Japanese", "Filipino": "Filipino", "Indian": "Indian",
}

@st.cache_data(ttl=300, show_spinner="Loading weekly metrics...")
def _fetch_weekly_metrics(cw_monday_str: str, pw_monday_str: str):
    """Fetch CW + PW metrics for two specific Monday-based DB weeks."""
    from data.db import query_df
    sql = f"""
    WITH
    eth_booking AS (
        SELECT order_week AS week, 'Booking' AS type, ethnicity_user,
               COUNT(DISTINCT buyer_id) AS all_buyer_cnt,
               COUNT(DISTINCT CASE WHEN daily_new_users_flag_order = 1 THEN buyer_id END) AS new_buyer_cnt,
               SUM(sub_total) AS value
        FROM metrics.order_product
        WHERE order_week IN (DATE '{cw_monday_str}', DATE '{pw_monday_str}')
          AND order_biz_type NOT IN ('MG', 'dashmart', 'B2B', 'tiktok', 'temu')
          AND sales_region_title NOT LIKE '%MG%'
        GROUP BY 1,2,3
    ),
    eth_revenue AS (
        SELECT delivery_week AS week, 'Revenue' AS type, ethnicity_user,
               NULL AS all_buyer_cnt, NULL AS new_buyer_cnt,
               SUM(sub_total) AS value
        FROM metrics.order_product
        WHERE delivery_week IN (DATE '{cw_monday_str}', DATE '{pw_monday_str}')
          AND order_biz_type NOT IN ('MG', 'dashmart', 'B2B', 'tiktok', 'temu')
          AND sales_region_title NOT LIKE '%MG%'
        GROUP BY 1,2,3
    ),
    company_booking AS (
        SELECT order_week AS week, 'Booking' AS type, 'Company' AS ethnicity_user,
               COUNT(DISTINCT buyer_id) AS all_buyer_cnt,
               COUNT(DISTINCT CASE WHEN daily_new_users_flag_order = 1 THEN buyer_id END) AS new_buyer_cnt,
               SUM(sub_total) AS value
        FROM metrics.order_product
        WHERE order_week IN (DATE '{cw_monday_str}', DATE '{pw_monday_str}')
          AND order_biz_type NOT IN ('MG', 'dashmart', 'B2B', 'tiktok', 'temu')
          AND sales_region_title NOT LIKE '%MG%'
        GROUP BY 1, 2, 3
    ),
    company_revenue AS (
        SELECT delivery_week AS week, 'Revenue' AS type, 'Company' AS ethnicity_user,
               NULL AS all_buyer_cnt, NULL AS new_buyer_cnt,
               SUM(sub_total) AS value
        FROM metrics.order_product
        WHERE delivery_week IN (DATE '{cw_monday_str}', DATE '{pw_monday_str}')
          AND order_biz_type NOT IN ('MG', 'dashmart', 'B2B', 'tiktok', 'temu')
          AND sales_region_title NOT LIKE '%MG%'
        GROUP BY 1, 2, 3
    )
    SELECT * FROM eth_booking
    UNION ALL SELECT * FROM eth_revenue
    UNION ALL SELECT * FROM company_booking
    UNION ALL SELECT * FROM company_revenue
    ORDER BY 1,2,3
    """
    return query_df(sql)

# Week multipliers (used by mock fallback and regional breakdown mock data)
m0 = _week_multiplier(week_idx, 0)
m1 = _week_multiplier(week_idx, 1)
m2 = _week_multiplier(week_idx, 2)
m3 = _week_multiplier(week_idx, 3)

# DB order_week / delivery_week are Sunday-based — same as the week picker
cw_sunday = week_start
pw_sunday = week_start - timedelta(days=7)

_live_data_source = None
try:
    df_m = _fetch_weekly_metrics(str(cw_sunday), str(pw_sunday))
    db_eth = _ETHNICITY_TO_DB.get(ethnicity, "Company")
    df_eth = df_m[df_m["ethnicity_user"] == db_eth].copy()
    df_eth["week_date"] = pd.to_datetime(df_eth["week"]).dt.date

    def _sum(wk, typ, col):
        sub = df_eth[(df_eth["week_date"] == wk) & (df_eth["type"] == typ)]
        return float(sub[col].fillna(0).sum())

    total_bookings_cw = _sum(cw_sunday, "Booking", "value")
    total_bookings_pw = _sum(pw_sunday, "Booking", "value")
    total_revenue_cw  = _sum(cw_sunday, "Revenue", "value")
    total_revenue_pw  = _sum(pw_sunday, "Revenue", "value")
    all_users_cw      = int(_sum(cw_sunday, "Booking", "all_buyer_cnt"))
    all_users_pw      = int(_sum(pw_sunday, "Booking", "all_buyer_cnt"))
    new_users_cw      = int(_sum(cw_sunday, "Booking", "new_buyer_cnt"))
    new_users_pw      = int(_sum(pw_sunday, "Booking", "new_buyer_cnt"))
    _live_data_source = f"🟢 Live · CW: {cw_sunday}  |  PW: {pw_sunday}"

except Exception as _live_err:
    # ── Fallback: mock data with week multiplier ──────────────────────────────
    kpis = WEEKLY_REVIEW_DATA["weeklyKPIs"]

    def _kv(field, sub):
        v = kpis.get(field, {})
        return v.get(sub, 0) if isinstance(v, dict) else v

    total_bookings_cw = round(_kv("totalBookings", "current") * scale["revenue"] * m0)
    total_bookings_pw = round(_kv("totalBookings", "previous") * scale["revenue"] * m1)
    total_revenue_cw  = round(_kv("totalRevenue",  "current") * scale["revenue"] * m0)
    total_revenue_pw  = round(_kv("totalRevenue",  "previous") * scale["revenue"] * m1)
    all_users_cw      = round(_kv("activeUsers",   "current") * scale["volume"]  * m2)
    all_users_pw      = round(_kv("activeUsers",   "previous") * scale["volume"] * m3)
    new_users_cw      = round(_kv("newUsers",      "current") * scale["volume"]  * m2)
    new_users_pw      = round(_kv("newUsers",      "previous") * scale["volume"] * m3)
    _live_data_source = f"🔵 Mock data  (live error: {_live_err})"

bk_wow  = _wow(total_bookings_cw, total_bookings_pw)
rev_wow = _wow(total_revenue_cw,  total_revenue_pw)
usr_wow = _wow(all_users_cw,      all_users_pw)
nu_wow  = _wow(new_users_cw,      new_users_pw)

st.caption(_live_data_source)

# ─── 4 KPI Cards ──────────────────────────────────────────────────────────────
st.markdown("---")
c1, c2, c3, c4 = st.columns(4)

def _kpi_button(col, label, value, wow, key, active_key):
    is_active = st.session_state[active_key] == key
    color = "#e3f2fd" if is_active else "#f9f9f9"
    wow_str = f"{'▲' if wow >= 0 else '▼'} {abs(wow):.1f}% WoW"
    col.markdown(
        f"""<div style='background:{color};border:1px solid #ccc;border-radius:8px;padding:12px;cursor:pointer'>
        <div style='font-size:13px;color:#666'>{label}</div>
        <div style='font-size:22px;font-weight:bold'>{value}</div>
        <div style='color:{"#2e7d32" if wow >= 0 else "#c62828"};font-size:12px'>{wow_str}</div>
        </div>""",
        unsafe_allow_html=True,
    )

with c1:
    st.metric("Total Bookings", f"${total_bookings_cw/1e6:.1f}M", delta=f"{bk_wow:+.1f}% WoW")
    if st.button("📊 Booking Drill-down", key="btn_bk", use_container_width=True):
        st.session_state.wr_active_kpi  = "bookings" if st.session_state.wr_active_kpi != "bookings" else None
        st.session_state.wr_user_panel  = None
with c2:
    st.metric("Total Revenue", f"${total_revenue_cw/1e6:.1f}M", delta=f"{rev_wow:+.1f}% WoW")
    if st.button("📊 Revenue Drill-down", key="btn_rev", use_container_width=True):
        st.session_state.wr_active_kpi  = "revenue" if st.session_state.wr_active_kpi != "revenue" else None
        st.session_state.wr_user_panel  = None
with c3:
    st.metric("All Users", f"{all_users_cw:,}", delta=f"{usr_wow:+.1f}% WoW")
    if st.button("👥 Active Users Panel", key="btn_usr", use_container_width=True):
        st.session_state.wr_user_panel  = "active" if st.session_state.wr_user_panel != "active" else None
        st.session_state.wr_active_kpi  = None
with c4:
    st.metric("New Users", f"{new_users_cw:,}", delta=f"{nu_wow:+.1f}% WoW")
    if st.button("🆕 New Users Panel", key="btn_nu", use_container_width=True):
        st.session_state.wr_user_panel  = "new" if st.session_state.wr_user_panel != "new" else None
        st.session_state.wr_active_kpi  = None

# ─── Daily trend data (live) ──────────────────────────────────────────────────
@st.cache_data(ttl=300, show_spinner="Loading daily trend...")
def _fetch_daily_trend(week_sunday_str: str):
    """Fetch daily booking/revenue/gm for the 7 days of the selected week (Sun–Sat)."""
    from data.db import query_df
    sql = f"""
    WITH
    eth_booking AS (
        SELECT order_day AS day, 'Booking' AS type, ethnicity_user,
               COUNT(DISTINCT buyer_id) AS all_buyer_cnt,
               COUNT(DISTINCT CASE WHEN daily_new_users_flag_order = 1 THEN buyer_id END) AS new_buyer_cnt,
               SUM(sub_total) AS value,
               1.0 * SUM(gm_margin) / NULLIF(SUM(gm_base), 0) * 100 AS gm
        FROM metrics.order_product
        WHERE order_day BETWEEN DATE '{week_sunday_str}' AND DATE '{week_sunday_str}' + 6
          AND order_biz_type NOT IN ('MG', 'dashmart', 'B2B', 'tiktok', 'temu')
          AND sales_region_title NOT LIKE '%MG%'
        GROUP BY 1,2,3
    ),
    eth_revenue AS (
        SELECT delivery_day AS day, 'Revenue' AS type, ethnicity_user,
               NULL AS all_buyer_cnt, NULL AS new_buyer_cnt,
               SUM(sub_total) AS value,
               1.0 * SUM(gm_margin) / NULLIF(SUM(gm_base), 0) * 100 AS gm
        FROM metrics.order_product
        WHERE delivery_day BETWEEN DATE '{week_sunday_str}' AND DATE '{week_sunday_str}' + 6
          AND order_biz_type NOT IN ('MG', 'dashmart', 'B2B', 'tiktok', 'temu')
          AND sales_region_title NOT LIKE '%MG%'
        GROUP BY 1,2,3
    ),
    company_booking AS (
        SELECT order_day AS day, 'Booking' AS type, 'Company' AS ethnicity_user,
               COUNT(DISTINCT buyer_id) AS all_buyer_cnt,
               COUNT(DISTINCT CASE WHEN daily_new_users_flag_order = 1 THEN buyer_id END) AS new_buyer_cnt,
               SUM(sub_total) AS value,
               1.0 * SUM(gm_margin) / NULLIF(SUM(gm_base), 0) * 100 AS gm
        FROM metrics.order_product
        WHERE order_day BETWEEN DATE '{week_sunday_str}' AND DATE '{week_sunday_str}' + 6
          AND order_biz_type NOT IN ('MG', 'dashmart', 'B2B', 'tiktok', 'temu')
          AND sales_region_title NOT LIKE '%MG%'
        GROUP BY 1,2,3
    ),
    company_revenue AS (
        SELECT delivery_day AS day, 'Revenue' AS type, 'Company' AS ethnicity_user,
               NULL AS all_buyer_cnt, NULL AS new_buyer_cnt,
               SUM(sub_total) AS value,
               1.0 * SUM(gm_margin) / NULLIF(SUM(gm_base), 0) * 100 AS gm
        FROM metrics.order_product
        WHERE delivery_day BETWEEN DATE '{week_sunday_str}' AND DATE '{week_sunday_str}' + 6
          AND order_biz_type NOT IN ('MG', 'dashmart', 'B2B', 'tiktok', 'temu')
          AND sales_region_title NOT LIKE '%MG%'
        GROUP BY 1,2,3
    )
    SELECT * FROM eth_booking
    UNION ALL SELECT * FROM eth_revenue
    UNION ALL SELECT * FROM company_booking
    UNION ALL SELECT * FROM company_revenue
    ORDER BY 1,2,3
    """
    return query_df(sql)

# Try fetching live daily data for the selected week
_df_trend_raw = None
try:
    _df_trend_raw = _fetch_daily_trend(str(week_start))
    _db_eth = _ETHNICITY_TO_DB.get(ethnicity, "Company")
    _df_trend_raw = _df_trend_raw[_df_trend_raw["ethnicity_user"] == _db_eth].copy()
    _df_trend_raw["day"] = pd.to_datetime(_df_trend_raw["day"]).dt.date
    _df_trend_raw["day_str"] = _df_trend_raw["day"].apply(lambda d: d.strftime("%m/%d"))
except Exception:
    _df_trend_raw = None

# ─── KPI Trend Chart ──────────────────────────────────────────────────────────
active_kpi = st.session_state.wr_active_kpi
user_panel = st.session_state.wr_user_panel

df_trend = None
bar_col = line_col = bar_label = line_label = chart_title = None

if active_kpi == "bookings":
    chart_title = "Booking & Gross Margin Trend"
    bar_label, line_label = "Daily Booking ($)", "GM%"
    if _df_trend_raw is not None:
        df_trend = _df_trend_raw[_df_trend_raw["type"] == "Booking"][["day_str", "value", "gm"]].rename(
            columns={"day_str": "date", "value": "booking"})
        bar_col, line_col = "booking", "gm"
    else:
        df_trend = pd.DataFrame(WEEKLY_DAILY_BOOKING_TREND)
        bar_col, line_col = "booking", "gm"

elif active_kpi == "revenue":
    chart_title = "Revenue & Gross Margin Trend"
    bar_label, line_label = "Daily Revenue ($)", "GM%"
    if _df_trend_raw is not None:
        df_trend = _df_trend_raw[_df_trend_raw["type"] == "Revenue"][["day_str", "value", "gm"]].rename(
            columns={"day_str": "date", "value": "revenue"})
        bar_col, line_col = "revenue", "gm"
    else:
        df_trend = pd.DataFrame(WEEKLY_DAILY_REVENUE_TREND)
        bar_col, line_col = "revenue", "gm"

elif user_panel == "active":
    chart_title = "Daily Active Users Trend"
    bar_label = "Active Buyers"
    if _df_trend_raw is not None:
        df_trend = _df_trend_raw[_df_trend_raw["type"] == "Booking"][["day_str", "all_buyer_cnt"]].rename(
            columns={"day_str": "date", "all_buyer_cnt": "activeUsers"})
        bar_col = "activeUsers"
    else:
        df_trend = pd.DataFrame(WEEKLY_DAILY_ACTIVE_USERS_TREND)
        bar_col = "activeUsers"
    line_col = None

elif user_panel == "new":
    chart_title = "Daily New Users Trend"
    bar_label = "New Buyers"
    if _df_trend_raw is not None:
        df_trend = _df_trend_raw[_df_trend_raw["type"] == "Booking"][["day_str", "new_buyer_cnt"]].rename(
            columns={"day_str": "date", "new_buyer_cnt": "newUsers"})
        bar_col = "newUsers"
    else:
        df_trend = pd.DataFrame(WEEKLY_DAILY_NEW_USERS_TREND)
        bar_col = "newUsers"
    line_col = None

if df_trend is not None and not df_trend.empty:
    if line_col:
        # Booking / Revenue: bar + GM% line on secondary axis
        fig_trend = make_subplots(specs=[[{"secondary_y": True}]])
        fig_trend.add_trace(
            go.Bar(name=bar_label, x=df_trend["date"], y=df_trend[bar_col], marker_color="#1565c0"),
            secondary_y=False,
        )
        fig_trend.add_trace(
            go.Scatter(name=line_label, x=df_trend["date"], y=df_trend[line_col],
                       mode="lines+markers", marker_color="#d32f2f"),
            secondary_y=True,
        )
        fig_trend.update_layout(title=chart_title, height=300, legend=dict(orientation="h", y=-0.2))
        fig_trend.update_yaxes(title_text=bar_label, secondary_y=False)
        fig_trend.update_yaxes(title_text=line_label, ticksuffix="%", secondary_y=True)
    else:
        # Active / New Users: bar only
        fig_trend = go.Figure()
        fig_trend.add_trace(go.Bar(name=bar_label, x=df_trend["date"], y=df_trend[bar_col], marker_color="#1565c0"))
        fig_trend.update_layout(title=chart_title, height=300, yaxis_title=bar_label)
    st.plotly_chart(fig_trend, use_container_width=True)

# ─── Active Users Panel ────────────────────────────────────────────────────────
if user_panel == "active":
    st.markdown("---")
    st.subheader("Active Users")

    reg_data = WEEKLY_REGIONAL_USERS
    sub_opts = ["All Users", "Active", "Dormant", "New"]
    sub_keys = ["all", "active", "dormant", "new"]
    sub_tab = st.radio("User Segment", sub_opts, horizontal=True, key="wr_user_sub_radio")
    st.session_state.wr_user_sub = sub_keys[sub_opts.index(sub_tab)]
    sub = st.session_state.wr_user_sub

    def _get_user_vals(row):
        if sub == "active":
            return row["activeUsers_cw"], row["activeUsers_pw"]
        elif sub == "dormant":
            return row["dormantUsers_cw"], row["dormantUsers_pw"]
        elif sub == "new":
            return row["newUsers_cw"], row["newUsers_pw"]
        else:
            return (row["activeUsers_cw"] + row["dormantUsers_cw"] + row["newUsers_cw"],
                    row["activeUsers_pw"] + row["dormantUsers_pw"] + row["newUsers_pw"])

    # Channel/Storefront breakdown only for Active sub-tab
    if sub == "active":
        tab_ch, tab_sf = st.tabs(["Traffic Channel", "Storefront"])
        for tab_obj, data_list, parent_col, parent_type in [
            (tab_ch, TRAFFIC_CHANNEL_DATA, "channel", "channel"),
            (tab_sf, STOREFRONT_BREAKDOWN_DATA, "storefront", "storefront"),
        ]:
            with tab_obj:
                for parent_row in data_list:
                    p_key = parent_row.get(parent_col, "")
                    cw_val = round(parent_row["activeUsers_cw"] * scale["volume"] * m2)
                    pw_val = round(parent_row["activeUsers_pw"] * scale["volume"] * m3)
                    wow_v  = _wow(cw_val, pw_val)
                    btn_label = f"{'▼' if st.session_state.wr_expanded_channel_row == p_key else '▶'} {p_key}  CW: {cw_val:,} | PW: {pw_val:,} | WoW: {wow_v:+.1f}%"
                    if st.button(btn_label, key=f"ch_{p_key}_{parent_type}", use_container_width=True):
                        st.session_state.wr_expanded_channel_row = p_key if st.session_state.wr_expanded_channel_row != p_key else None
                    if st.session_state.wr_expanded_channel_row == p_key:
                        sub_rows = [r for r in ACTIVE_USER_DRILLDOWN if r["parent"] == p_key and r["parentType"] == parent_type]
                        if sub_rows:
                            df_sub = pd.DataFrame(sub_rows)
                            df_sub["CW"] = (df_sub["activeUsers_cw"] * scale["volume"] * m2).round().astype(int)
                            df_sub["PW"] = (df_sub["activeUsers_pw"] * scale["volume"] * m3).round().astype(int)
                            df_sub["WoW%"] = ((df_sub["CW"] - df_sub["PW"]) / df_sub["PW"] * 100).round(1).apply(lambda v: f"{v:+.1f}%")
                            st.dataframe(df_sub[["region", "CW", "PW", "WoW%"]], hide_index=True, use_container_width=True)

    # By Region table
    st.markdown(f"#### {'Active' if sub == 'active' else sub.capitalize()} Users by Region")
    for reg in reg_data:
        cw_v, pw_v = _get_user_vals(reg)
        cw_s = round(cw_v * scale["volume"] * m2)
        pw_s = round(pw_v * scale["volume"] * m3)
        wow_v = _wow(cw_s, pw_s)
        region = reg["region"]
        btn_label = f"{'▼' if st.session_state.wr_expanded_user_region == region else '▶'} {region}  CW: {cw_s:,} | PW: {pw_s:,} | WoW: {wow_v:+.1f}%"
        if st.button(btn_label, key=f"ureg_{region}_{sub}", use_container_width=True):
            st.session_state.wr_expanded_user_region = region if st.session_state.wr_expanded_user_region != region else None
        if st.session_state.wr_expanded_user_region == region:
            cat_rows = [r for r in WEEKLY_REGIONAL_USER_CATEGORIES if r["region"] == region]
            if cat_rows:
                df_cat = pd.DataFrame(cat_rows)
                if sub == "active":
                    cw_col, pw_col = "activeUsers_cw", "activeUsers_pw"
                elif sub == "dormant":
                    cw_col, pw_col = "dormantUsers_cw", "dormantUsers_pw"
                elif sub == "new":
                    cw_col, pw_col = "newUsers_cw", "newUsers_pw"
                else:
                    df_cat["_cw"] = df_cat["activeUsers_cw"] + df_cat["dormantUsers_cw"] + df_cat["newUsers_cw"]
                    df_cat["_pw"] = df_cat["activeUsers_pw"] + df_cat["dormantUsers_pw"] + df_cat["newUsers_pw"]
                    cw_col, pw_col = "_cw", "_pw"
                df_cat["CW"] = (df_cat[cw_col] * scale["volume"] * m2).round().astype(int)
                df_cat["PW"] = (df_cat[pw_col] * scale["volume"] * m3).round().astype(int)
                df_cat["WoW%"] = ((df_cat["CW"] - df_cat["PW"]) / df_cat["PW"] * 100).round(1).apply(lambda v: f"{v:+.1f}%")
                st.dataframe(df_cat[["category", "CW", "PW", "WoW%"]], hide_index=True, use_container_width=True)

elif user_panel == "new":
    st.markdown("---")
    st.subheader("New Users by Region")
    for reg in WEEKLY_REGIONAL_USERS:
        cw_s = round(reg["newUsers_cw"] * scale["volume"] * m2)
        pw_s = round(reg["newUsers_pw"] * scale["volume"] * m3)
        wow_v = _wow(cw_s, pw_s)
        region = reg["region"]
        btn_label = f"{'▼' if st.session_state.wr_expanded_user_region == region else '▶'} {region}  CW: {cw_s:,} | PW: {pw_s:,} | WoW: {wow_v:+.1f}%"
        if st.button(btn_label, key=f"nureg_{region}", use_container_width=True):
            st.session_state.wr_expanded_user_region = region if st.session_state.wr_expanded_user_region != region else None
        if st.session_state.wr_expanded_user_region == region:
            cat_rows = [r for r in WEEKLY_REGIONAL_USER_CATEGORIES if r["region"] == region]
            if cat_rows:
                df_cat = pd.DataFrame(cat_rows)
                df_cat["CW"] = (df_cat["newUsers_cw"] * scale["volume"] * m2).round().astype(int)
                df_cat["PW"] = (df_cat["newUsers_pw"] * scale["volume"] * m3).round().astype(int)
                df_cat["WoW%"] = ((df_cat["CW"] - df_cat["PW"]) / df_cat["PW"] * 100).round(1).apply(lambda v: f"{v:+.1f}%")
                st.dataframe(df_cat[["category", "CW", "PW", "WoW%"]], hide_index=True, use_container_width=True)

# ─── Regional Breakdown (Bookings / Revenue) ──────────────────────────────────
if active_kpi in ("bookings", "revenue"):
    st.markdown("---")
    st.subheader(f"Regional Breakdown — {'Bookings' if active_kpi == 'bookings' else 'Revenue'}")

    val_cw_col = "bookings_cw" if active_kpi == "bookings" else "revenue_cw"
    val_pw_col = "bookings_pw" if active_kpi == "bookings" else "revenue_pw"

    for reg in WEEKLY_REGIONAL_REVENUE:
        cw_s = round(reg[val_cw_col] * scale["revenue"] * m0)
        pw_s = round(reg[val_pw_col] * scale["revenue"] * m1)
        wow_v = _wow(cw_s, pw_s)
        region = reg["region"]
        btn_label = f"{'▼' if st.session_state.wr_expanded_region == region else '▶'} {region}  CW: ${cw_s:,.0f} | PW: ${pw_s:,.0f} | WoW: {wow_v:+.1f}%"
        if st.button(btn_label, key=f"reg_{region}_{active_kpi}", use_container_width=True):
            st.session_state.wr_expanded_region = region if st.session_state.wr_expanded_region != region else None
            st.session_state.wr_expanded_cat_key = None

        if st.session_state.wr_expanded_region == region:
            cat_rows = [r for r in WEEKLY_REGIONAL_CATEGORIES if r["region"] == region]
            if cat_rows:
                for cat_row in cat_rows:
                    cw_c = round(cat_row[val_cw_col] * scale["revenue"] * m0)
                    pw_c = round(cat_row[val_pw_col] * scale["revenue"] * m1)
                    wow_c = _wow(cw_c, pw_c)
                    cat = cat_row["category"]
                    cat_key = f"{region}::{cat}"
                    cat_btn = f"  {'▼' if st.session_state.wr_expanded_cat_key == cat_key else '▶'} {cat}  CW: ${cw_c:,.0f} | PW: ${pw_c:,.0f} | WoW: {wow_c:+.1f}%"
                    if st.button(cat_btn, key=f"cat_{cat_key}_{active_kpi}", use_container_width=True):
                        st.session_state.wr_expanded_cat_key = cat_key if st.session_state.wr_expanded_cat_key != cat_key else None

# ─── Top/Underperformer tables ─────────────────────────────────────────────────
st.markdown("---")
st.subheader("Top Performers")
top_df = pd.DataFrame(WEEKLY_REVIEW_DATA["topPerformers"])
if not top_df.empty and "revenue_cw" in top_df.columns:
    top_df["Revenue CW"] = (top_df["revenue_cw"] * scale["revenue"]).round(0).astype(int).apply(lambda v: f"${v:,}")
    if "revenue_pw" in top_df.columns:
        top_df["Revenue PW"] = (top_df["revenue_pw"] * scale["revenue"]).round(0).astype(int).apply(lambda v: f"${v:,}")
    st.dataframe(top_df, hide_index=True, use_container_width=True)

st.subheader("Underperformers — Action Items")
under_df = pd.DataFrame(WEEKLY_REVIEW_DATA["underperformers"])
if not under_df.empty:
    st.dataframe(under_df, hide_index=True, use_container_width=True)

st.caption("Bookings = orders placed ($) · Revenue = delivered orders ($)")

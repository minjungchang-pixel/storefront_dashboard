import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date, timedelta
from data.mock_data import (
    WEEKLY_REVIEW_DATA, WEEKLY_REGIONAL_REVENUE,
    WEEKLY_REGIONAL_CATEGORIES, WEEKLY_REGIONAL_USERS,
    WEEKLY_REGIONAL_USER_CATEGORIES,
)
from components.ethnicity_filter import render_ethnicity_filter, get_scale

st.set_page_config(page_title="Weekly Review", layout="wide")

st.title("Weekly Business Review")

ethnicity = render_ethnicity_filter(label_overrides={"Total": "Company"})
scale = get_scale(ethnicity)

# ─── Week picker ──────────────────────────────────────────────────────────────
today = date.today()
# Snap to previous Sunday
days_since_sunday = (today.weekday() + 1) % 7
current_sunday = today - timedelta(days=days_since_sunday)
default_sunday = current_sunday - timedelta(days=7)

selected_date = st.date_input("Select week (Sunday start)", value=default_sunday)
# Snap to nearest Sunday
wd = (selected_date.weekday() + 1) % 7
week_start = selected_date - timedelta(days=wd)
week_label = f"Week of {week_start.strftime('%b %d, %Y')}"
st.caption(f"Showing: {week_label}")

st.divider()

# ─── Scaled KPIs ──────────────────────────────────────────────────────────────
kpis = WEEKLY_REVIEW_DATA["weeklyKPIs"]

total_bookings_cw = round(kpis["totalBookings"]["current"] * scale["volume"])
total_bookings_pw = round(kpis["totalBookings"]["previous"] * scale["volume"])
total_revenue_cw  = round(kpis["totalRevenue"]["current"]  * scale["revenue"])
total_revenue_pw  = round(kpis["totalRevenue"]["previous"]  * scale["revenue"])
avg_ctr_cw        = round(kpis["avgCTR"]["current"] * scale["ctr"], 2)
avg_ctr_pw        = round(kpis["avgCTR"]["previous"] * scale["ctr"], 2)
avg_cvr_cw        = round(kpis["avgCVR"]["current"] * scale["cvr"], 2)
avg_cvr_pw        = round(kpis["avgCVR"]["previous"] * scale["cvr"], 2)
active_users_cw   = round(kpis["activeUsers"]["current"]  * scale["volume"])
active_users_pw   = round(kpis["activeUsers"]["previous"]  * scale["volume"])
new_users_cw      = round(kpis["newUsers"]["current"]     * scale["volume"])
new_users_pw      = round(kpis["newUsers"]["previous"]     * scale["volume"])
dormant_users_cw  = round(kpis["dormantUsers"]["current"] * scale["volume"])
dormant_users_pw  = round(kpis["dormantUsers"]["previous"] * scale["volume"])

def wow(cw, pw):
    if pw == 0:
        return 0.0
    return round((cw - pw) / pw * 100, 1)

# KPI cards row
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Bookings", f"{total_bookings_cw:,}",  delta=f"{wow(total_bookings_cw, total_bookings_pw):+.1f}% WoW")
col2.metric("Total Revenue",  f"${total_revenue_cw:,}",  delta=f"{wow(total_revenue_cw,  total_revenue_pw):+.1f}% WoW")
col3.metric("Avg CTR",        f"{avg_ctr_cw:.2f}%",      delta=f"{wow(avg_ctr_cw, avg_ctr_pw):+.1f}% WoW")
col4.metric("Avg CVR",        f"{avg_cvr_cw:.2f}%",      delta=f"{wow(avg_cvr_cw, avg_cvr_pw):+.1f}% WoW")

st.divider()

# ─── Drill-down tabs ──────────────────────────────────────────────────────────
tab_bookings, tab_users, tab_new_users = st.tabs([
    "Bookings & Revenue by Region",
    "Active & Dormant Users",
    "New Users",
])

# ── Tab 1: Bookings & Revenue ──────────────────────────────────────────────────
with tab_bookings:
    st.subheader("Bookings & Revenue by Region")
    rows = []
    for reg in WEEKLY_REGIONAL_REVENUE:
        b_cw = round(reg["bookings_cw"] * scale["volume"])
        b_pw = round(reg["bookings_pw"] * scale["volume"])
        r_cw = round(reg["revenue_cw"]  * scale["revenue"])
        r_pw = round(reg["revenue_pw"]  * scale["revenue"])
        rows.append({
            "Region": reg["region"],
            "Bookings CW": b_cw, "Bookings PW": b_pw, "Bookings WoW": f"{wow(b_cw, b_pw):+.1f}%",
            "Revenue CW": f"${r_cw:,}", "Revenue PW": f"${r_pw:,}", "Revenue WoW": f"{wow(r_cw, r_pw):+.1f}%",
        })
    df_rev = pd.DataFrame(rows)
    st.dataframe(df_rev, use_container_width=True, hide_index=True)

    # Category breakdown per region
    st.markdown("#### Category Breakdown")
    region_options = [r["region"] for r in WEEKLY_REGIONAL_REVENUE]
    selected_region = st.selectbox("Select Region", region_options, key="rev_region")
    cat_rows = [
        c for c in WEEKLY_REGIONAL_CATEGORIES if c["region"] == selected_region
    ]
    if cat_rows:
        cat_df = []
        for c in cat_rows:
            b_cw = round(c["bookings_cw"] * scale["volume"])
            b_pw = round(c["bookings_pw"] * scale["volume"])
            r_cw = round(c["revenue_cw"]  * scale["revenue"])
            r_pw = round(c["revenue_pw"]  * scale["revenue"])
            cat_df.append({
                "Category": c["category"],
                "Bookings CW": b_cw, "Bookings PW": b_pw, "Bookings WoW": f"{wow(b_cw, b_pw):+.1f}%",
                "Revenue CW": f"${r_cw:,}", "Revenue PW": f"${r_pw:,}", "Revenue WoW": f"{wow(r_cw, r_pw):+.1f}%",
            })
        st.dataframe(pd.DataFrame(cat_df), use_container_width=True, hide_index=True)

# ── Tab 2: Active & Dormant ────────────────────────────────────────────────────
with tab_users:
    st.subheader("Active & Dormant Users by Region")
    st.metric("Active Users",  f"{active_users_cw:,}",  delta=f"{wow(active_users_cw,  active_users_pw):+.1f}% WoW")
    st.metric("Dormant Users", f"{dormant_users_cw:,}", delta=f"{wow(dormant_users_cw, dormant_users_pw):+.1f}% WoW")

    user_rows = []
    for reg in WEEKLY_REGIONAL_USERS:
        a_cw = round(reg["activeUsers_cw"]  * scale["volume"])
        a_pw = round(reg["activeUsers_pw"]  * scale["volume"])
        d_cw = round(reg["dormantUsers_cw"] * scale["volume"])
        d_pw = round(reg["dormantUsers_pw"] * scale["volume"])
        user_rows.append({
            "Region": reg["region"],
            "Active CW": a_cw, "Active PW": a_pw, "Active WoW": f"{wow(a_cw, a_pw):+.1f}%",
            "Dormant CW": d_cw, "Dormant PW": d_pw, "Dormant WoW": f"{wow(d_cw, d_pw):+.1f}%",
        })
    st.dataframe(pd.DataFrame(user_rows), use_container_width=True, hide_index=True)

    # Category breakdown
    st.markdown("#### Category Breakdown")
    u_region = st.selectbox("Select Region", [r["region"] for r in WEEKLY_REGIONAL_USERS], key="user_region")
    uc_rows = [c for c in WEEKLY_REGIONAL_USER_CATEGORIES if c["region"] == u_region]
    if uc_rows:
        uc_df = []
        for c in uc_rows:
            a_cw = round(c["activeUsers_cw"]  * scale["volume"])
            a_pw = round(c["activeUsers_pw"]  * scale["volume"])
            d_cw = round(c["dormantUsers_cw"] * scale["volume"])
            d_pw = round(c["dormantUsers_pw"] * scale["volume"])
            uc_df.append({
                "Category": c["category"],
                "Active CW": a_cw, "Active PW": a_pw, "Active WoW": f"{wow(a_cw, a_pw):+.1f}%",
                "Dormant CW": d_cw, "Dormant PW": d_pw, "Dormant WoW": f"{wow(d_cw, d_pw):+.1f}%",
            })
        st.dataframe(pd.DataFrame(uc_df), use_container_width=True, hide_index=True)

# ── Tab 3: New Users ───────────────────────────────────────────────────────────
with tab_new_users:
    st.subheader("New Users by Region")
    st.metric("New Users", f"{new_users_cw:,}", delta=f"{wow(new_users_cw, new_users_pw):+.1f}% WoW")

    nu_rows = []
    for reg in WEEKLY_REGIONAL_USERS:
        n_cw = round(reg["newUsers_cw"] * scale["volume"])
        n_pw = round(reg["newUsers_pw"] * scale["volume"])
        nu_rows.append({
            "Region": reg["region"],
            "New Users CW": n_cw, "New Users PW": n_pw, "WoW": f"{wow(n_cw, n_pw):+.1f}%",
        })
    st.dataframe(pd.DataFrame(nu_rows), use_container_width=True, hide_index=True)

    st.markdown("#### Category Breakdown")
    nu_region = st.selectbox("Select Region", [r["region"] for r in WEEKLY_REGIONAL_USERS], key="nu_region")
    nuc_rows = [c for c in WEEKLY_REGIONAL_USER_CATEGORIES if c["region"] == nu_region]
    if nuc_rows:
        nuc_df = []
        for c in nuc_rows:
            n_cw = round(c["newUsers_cw"] * scale["volume"])
            n_pw = round(c["newUsers_pw"] * scale["volume"])
            nuc_df.append({
                "Category": c["category"],
                "New Users CW": n_cw, "New Users PW": n_pw, "WoW": f"{wow(n_cw, n_pw):+.1f}%",
            })
        st.dataframe(pd.DataFrame(nuc_df), use_container_width=True, hide_index=True)

st.divider()

# ─── Daily trend chart ────────────────────────────────────────────────────────
st.subheader("Daily Trend This Week")
trend = WEEKLY_REVIEW_DATA["weeklyDailyTrend"]
df_trend = pd.DataFrame(trend)
df_trend["bookings"] = (df_trend["bookings"] * scale["volume"]).round().astype(int)
df_trend["revenue"]  = (df_trend["revenue"]  * scale["revenue"]).round().astype(int)

fig = px.line(df_trend, x="day", y=["bookings", "revenue"],
              markers=True, labels={"value": "", "day": "", "variable": ""},
              color_discrete_map={"bookings": "#2e7d32", "revenue": "#1565c0"})
fig.update_layout(height=320, legend_title="")
st.plotly_chart(fig, use_container_width=True)

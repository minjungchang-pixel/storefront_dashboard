import math
from datetime import date, timedelta

import pandas as pd
import plotly.express as px
import streamlit as st

from components.ethnicity_filter import render_ethnicity_filter, get_scale
from data.mock_data import (
    EMAIL_CAMPAIGNS, APP_PUSH_CAMPAIGNS, CAMPAIGN_DAILY_METRICS,
)

st.set_page_config(page_title="Lifecycle Management", layout="wide")

# ─── Week picker ──────────────────────────────────────────────────────────────
BASE_SUNDAY = date(2026, 5, 11)

def _week_multiplier(week_idx: int, slot: int) -> float:
    x = math.sin(week_idx * 7 + slot + 1) * 10000
    frac = x - math.floor(x)
    return 0.9 + frac * 0.2

def _snap_sunday(d: date) -> date:
    days_back = (d.weekday() + 1) % 7
    return d - timedelta(days=days_back)

st.title("Lifecycle Management")
st.caption("Email and push campaign performance by user segment")

if "lc_week_start" not in st.session_state:
    st.session_state.lc_week_start = BASE_SUNDAY

col_w1, col_w2, _ = st.columns([2, 2, 4])
with col_w1:
    raw = st.date_input("Week Start", value=st.session_state.lc_week_start, key="lc_raw_date")
    snapped = _snap_sunday(raw)
    if snapped != st.session_state.lc_week_start:
        st.session_state.lc_week_start = snapped
        st.rerun()
    week_start = st.session_state.lc_week_start
    week_end   = week_start + timedelta(days=6)
with col_w2:
    st.date_input("Week End", value=week_end, disabled=True)

week_idx = (BASE_SUNDAY - week_start).days // 7

ethnicity = render_ethnicity_filter()
scale = get_scale(ethnicity)

# ─── Channel selector ─────────────────────────────────────────────────────────
channel = st.radio("Channel", ["Email", "App Push"], horizontal=True)

st.divider()

EMAIL_OUTER = {"new": "New User", "active": "Active User", "dormant": "Dormant User"}
EMAIL_ACTIVE_SUB = {
    "active_all":   "Active All",
    "active_1to2":  "1 to 2 Orders",
    "active_3plus": "3+ Orders",
}

PUSH_SEGMENTS = {"new": "New User", "active": "Active User", "dormant": "Dormant User"}

if channel == "Email":
    outer_keys   = list(EMAIL_OUTER.keys())
    outer_labels = list(EMAIL_OUTER.values())
    campaigns_src = EMAIL_CAMPAIGNS
    channel_key   = "email"
else:
    outer_keys   = list(PUSH_SEGMENTS.keys())
    outer_labels = list(PUSH_SEGMENTS.values())
    campaigns_src = APP_PUSH_CAMPAIGNS
    channel_key   = "push"

outer_tabs = st.tabs(outer_labels)

for tab, outer_key, outer_label in zip(outer_tabs, outer_keys, outer_labels):
    # For Email active, resolve to a specific sub-segment
    if channel == "Email" and outer_key == "active":
        sub_keys   = list(EMAIL_ACTIVE_SUB.keys())
        sub_labels = list(EMAIL_ACTIVE_SUB.values())
        with tab:
            sub_tab_objs = st.tabs(sub_labels)
        sub_iter = zip(sub_tab_objs, sub_keys, sub_labels)
    else:
        sub_iter = [(tab, outer_key if channel != "Email" else outer_key, outer_label)]

    for subtab, seg_key, seg_label in sub_iter:
        with subtab:
            seg_campaigns = [c for c in campaigns_src if c["segment"] == seg_key]

            # ── KPI cards ────────────────────────────────────────────────────
            if seg_campaigns:
                wm0 = _week_multiplier(week_idx, 0)
                wm1 = _week_multiplier(week_idx, 1)
                wm2 = _week_multiplier(week_idx, 2)
                wm3 = _week_multiplier(week_idx, 3)
                avg_open = round(
                    sum(c["openRate"] for c in seg_campaigns) / len(seg_campaigns) * scale["openRate"] * wm0, 2
                )
                avg_ctr = round(
                    sum(c["ctr"] for c in seg_campaigns) / len(seg_campaigns) * scale["ctr"] * wm1, 2
                )
                avg_conv = round(
                    sum(c["conversionRate"] for c in seg_campaigns) / len(seg_campaigns) * scale["cvr"] * wm2, 2
                )
                total_rcpt = round(sum(c["recipients"] for c in seg_campaigns) * scale["volume"] * wm3)

                c1, c2, c3, c4 = st.columns(4)
                c1.metric("Total Recipients",    f"{total_rcpt:,}")
                c2.metric("Avg Open Rate",       f"{avg_open:.2f}%")
                c3.metric("Avg CTR",             f"{avg_ctr:.2f}%")
                c4.metric("Avg Conversion Rate", f"{avg_conv:.2f}%")
            else:
                st.info("No campaigns for this segment.")
                continue

            # ── 30-day trend chart ────────────────────────────────────────────
            daily = [
                d for d in CAMPAIGN_DAILY_METRICS
                if d["channel"] == channel_key and d["segment"] == seg_key
            ]
            if daily:
                df_daily = pd.DataFrame(daily)
                df_daily["openRate"] = (df_daily["openRate"] * scale["openRate"] * wm0).round(2)
                df_daily["ctr"]      = (df_daily["ctr"]      * scale["ctr"]      * wm1).round(2)

                fig = px.line(
                    df_daily, x="date", y=["openRate", "ctr"],
                    markers=False,
                    labels={"value": "Rate %", "date": "", "variable": ""},
                    color_discrete_map={"openRate": "#2e7d32", "ctr": "#1565c0"},
                    title="30-Day Open Rate & CTR Trend",
                )
                fig.update_layout(height=280, legend_title="")
                st.plotly_chart(fig, use_container_width=True)

            # ── Campaign table ────────────────────────────────────────────────
            st.markdown("#### Campaigns")
            df_camp = pd.DataFrame([{
                "Name":            c["name"],
                "Sent Date":       c["sentDate"],
                "Recipients":      f"{round(c['recipients'] * scale['volume'] * wm3):,}",
                "Open Rate":       f"{round(c['openRate']       * scale['openRate'] * wm0, 2):.2f}%",
                "CTR":             f"{round(c['ctr']            * scale['ctr']      * wm1, 2):.2f}%",
                "Conversion Rate": f"{round(c['conversionRate'] * scale['cvr']      * wm2, 2):.2f}%",
            } for c in seg_campaigns])
            st.dataframe(df_camp, use_container_width=True, hide_index=True)

import streamlit as st
import pandas as pd
import plotly.express as px
from data.mock_data import (
    EMAIL_CAMPAIGNS, APP_PUSH_CAMPAIGNS, CAMPAIGN_DAILY_METRICS,
)
from components.ethnicity_filter import render_ethnicity_filter, get_scale

st.set_page_config(page_title="Lifecycle Management", layout="wide")

st.title("Lifecycle Management")
ethnicity = render_ethnicity_filter()
scale = get_scale(ethnicity)

# ─── Channel selector ─────────────────────────────────────────────────────────
channel = st.radio("Channel", ["Email", "App Push"], horizontal=True)

st.divider()

EMAIL_SEGMENTS = {
    "new":          "New Users",
    "active_all":   "Active — All",
    "active_1to2":  "Active — 1–2 Orders",
    "active_3plus": "Active — 3+ Orders",
    "dormant":      "Dormant",
}

PUSH_SEGMENTS = {
    "new":     "New Users",
    "active":  "Active",
    "dormant": "Dormant",
}

if channel == "Email":
    segments = EMAIL_SEGMENTS
    campaigns = EMAIL_CAMPAIGNS
    channel_key = "email"
else:
    segments = PUSH_SEGMENTS
    campaigns = APP_PUSH_CAMPAIGNS
    channel_key = "push"

# Segment tabs
seg_labels = list(segments.values())
seg_keys   = list(segments.keys())
seg_tabs   = st.tabs(seg_labels)

for tab, seg_key, seg_label in zip(seg_tabs, seg_keys, seg_labels):
    with tab:
        seg_campaigns = [c for c in campaigns if c["segment"] == seg_key]

        # ── KPI cards ────────────────────────────────────────────────────────
        if seg_campaigns:
            avg_open = round(
                sum(c["openRate"] for c in seg_campaigns) / len(seg_campaigns) * scale["openRate"], 2
            )
            avg_ctr = round(
                sum(c["ctr"] for c in seg_campaigns) / len(seg_campaigns) * scale["ctr"], 2
            )
            avg_conv = round(
                sum(c["conversionRate"] for c in seg_campaigns) / len(seg_campaigns) * scale["cvr"], 2
            )
            total_rcpt = sum(c["recipients"] for c in seg_campaigns)

            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Avg Open Rate",      f"{avg_open:.2f}%")
            c2.metric("Avg CTR",            f"{avg_ctr:.2f}%")
            c3.metric("Avg Conversion Rate", f"{avg_conv:.2f}%")
            c4.metric("Total Recipients",    f"{total_rcpt:,}")
        else:
            st.info("No campaigns for this segment.")
            continue

        # ── 30-day trend chart ────────────────────────────────────────────────
        daily = [
            d for d in CAMPAIGN_DAILY_METRICS
            if d["channel"] == channel_key and d["segment"] == seg_key
        ]
        if daily:
            df_daily = pd.DataFrame(daily)
            df_daily["openRate"] = (df_daily["openRate"] * scale["openRate"]).round(2)
            df_daily["ctr"]      = (df_daily["ctr"]      * scale["ctr"]).round(2)

            fig = px.line(
                df_daily, x="date", y=["openRate", "ctr"],
                markers=False,
                labels={"value": "Rate %", "date": "", "variable": ""},
                color_discrete_map={"openRate": "#2e7d32", "ctr": "#1565c0"},
                title="30-Day Open Rate & CTR Trend",
            )
            fig.update_layout(height=280, legend_title="")
            st.plotly_chart(fig, use_container_width=True)

        # ── Campaign table ────────────────────────────────────────────────────
        st.markdown("#### Campaigns")
        df_camp = pd.DataFrame([{
            "Name":            c["name"],
            "Sent Date":       c["sentDate"],
            "Recipients":      f"{c['recipients']:,}",
            "Open Rate":       f"{round(c['openRate']      * scale['openRate'], 2):.2f}%",
            "CTR":             f"{round(c['ctr']           * scale['ctr'],      2):.2f}%",
            "Conversion Rate": f"{round(c['conversionRate']* scale['cvr'],      2):.2f}%",
        } for c in seg_campaigns])
        st.dataframe(df_camp, use_container_width=True, hide_index=True)

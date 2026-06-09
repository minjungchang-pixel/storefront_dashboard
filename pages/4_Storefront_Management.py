import streamlit as st
import pandas as pd
import plotly.express as px
from data.mock_data import (
    CAROUSEL_ITEMS, PORTAL_TOP_ITEMS, POPUP_ITEMS,
    ICON_ITEMS, EDITOR_PICK_ITEMS, SUBCATEGORY_ITEMS,
    WEEKLY_REVIEW_DATA,
)
from components.ethnicity_filter import render_ethnicity_filter, get_scale

st.set_page_config(page_title="Storefront Management", layout="wide")

st.title("Storefront Management")
ethnicity = render_ethnicity_filter()
scale = get_scale(ethnicity)

st.divider()

# ─── Element type tabs ────────────────────────────────────────────────────────
tab_banners, tab_icons, tab_picks, tab_subcat = st.tabs([
    "Banners", "Icons", "Editor's Pick", "Sub-category",
])

def _item_table(items: list, scale_factor: float):
    rows = []
    for it in items:
        imps   = round(it["impressions"] * scale_factor)
        clicks = round(it["clicks"]      * scale_factor)
        ctr    = round(it["ctr"] * scale["ctr"], 2)
        rows.append({
            "Pos": it["position"],
            "Name": it["name"],
            "Impressions": f"{imps:,}",
            "Clicks": f"{clicks:,}",
            "CTR%": f"{ctr:.2f}%",
        })
    return pd.DataFrame(rows)

def _kpi_row(items: list, label: str, scale_factor: float):
    total_imps   = round(sum(it["impressions"] for it in items) * scale_factor)
    total_clicks = round(sum(it["clicks"]      for it in items) * scale_factor)
    avg_ctr      = round(sum(it["ctr"] for it in items) / len(items) * scale["ctr"], 2)
    c1, c2, c3 = st.columns(3)
    c1.metric(f"{label} Impressions", f"{total_imps:,}")
    c2.metric(f"{label} Clicks",      f"{total_clicks:,}")
    c3.metric(f"{label} Avg CTR",     f"{avg_ctr:.2f}%")

# ── Banners tab ────────────────────────────────────────────────────────────────
with tab_banners:
    banner_tab1, banner_tab2, banner_tab3 = st.tabs(["Carousel", "Portal Top", "Pop-up"])

    with banner_tab1:
        _kpi_row(CAROUSEL_ITEMS, "Carousel", scale["volume"])
        st.dataframe(_item_table(CAROUSEL_ITEMS, scale["volume"]), use_container_width=True, hide_index=True)

    with banner_tab2:
        _kpi_row(PORTAL_TOP_ITEMS, "Portal Top", scale["volume"])
        st.dataframe(_item_table(PORTAL_TOP_ITEMS, scale["volume"]), use_container_width=True, hide_index=True)

    with banner_tab3:
        _kpi_row(POPUP_ITEMS, "Pop-up", scale["volume"])
        st.dataframe(_item_table(POPUP_ITEMS, scale["volume"]), use_container_width=True, hide_index=True)

# ── Icons tab ─────────────────────────────────────────────────────────────────
with tab_icons:
    _kpi_row(ICON_ITEMS, "Icons", scale["volume"])
    st.dataframe(_item_table(ICON_ITEMS, scale["volume"]), use_container_width=True, hide_index=True)

# ── Editor's Pick tab ─────────────────────────────────────────────────────────
with tab_picks:
    _kpi_row(EDITOR_PICK_ITEMS, "Editor's Pick", scale["volume"])
    st.dataframe(_item_table(EDITOR_PICK_ITEMS, scale["volume"]), use_container_width=True, hide_index=True)

# ── Sub-category tab ──────────────────────────────────────────────────────────
with tab_subcat:
    _kpi_row(SUBCATEGORY_ITEMS, "Sub-category", scale["volume"])
    st.dataframe(_item_table(SUBCATEGORY_ITEMS, scale["volume"]), use_container_width=True, hide_index=True)

st.divider()

# ─── Top Performers ───────────────────────────────────────────────────────────
st.subheader("Top Performers")
top = WEEKLY_REVIEW_DATA["topPerformers"]
df_top = pd.DataFrame([{
    "Name":        t["name"],
    "Type":        t["type"],
    "Impressions": round(t["impressions"] * scale["volume"]),
    "Clicks":      round(t["clicks"]      * scale["volume"]),
    "CTR%":        f"{round(t['ctr'] * scale['ctr'], 2):.2f}%",
    "Bookings":    round(t["bookings"]    * scale["volume"]),
} for t in top])
st.dataframe(df_top, use_container_width=True, hide_index=True)

# ─── Underperformers ──────────────────────────────────────────────────────────
st.subheader("Underperformers")
under = WEEKLY_REVIEW_DATA["underperformers"]
df_under = pd.DataFrame([{
    "Name":           u["name"],
    "Type":           u["type"],
    "CTR Δ%":         f"{u['ctrChange']:+.1f}%",
    "Booking Δ%":     f"{u['bookingChange']:+.1f}%",
    "Region":         u["region"],
    "Status":         u["status"],
} for u in under])
st.dataframe(df_under, use_container_width=True, hide_index=True)

st.divider()

# ─── Region bookings bar chart ────────────────────────────────────────────────
st.subheader("Bookings by Region (WoW)")
region_data = WEEKLY_REVIEW_DATA["weeklyRegionData"]
df_reg = pd.DataFrame([{
    "Region":   r["region"],
    "Bookings": round(r["bookings"] * scale["volume"]),
    "WoW%":     r["wowChange"],
} for r in region_data])

fig = px.bar(
    df_reg, x="Region", y="Bookings",
    color="WoW%",
    color_continuous_scale=["#d32f2f", "#ffc107", "#388e3c"],
    text=df_reg["WoW%"].apply(lambda v: f"{v:+.1f}%"),
    labels={"Bookings": "Bookings CW"},
)
fig.update_traces(textposition="outside")
fig.update_layout(coloraxis_showscale=False, height=340)
st.plotly_chart(fig, use_container_width=True)

import math
from datetime import date, timedelta

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from components.ethnicity_filter import render_ethnicity_filter, get_scale
from data.mock_data import (
    BANNER_TYPE_KPIS,
    CAROUSEL_ITEMS, PORTAL_TOP_ITEMS, POPUP_ITEMS,
    ICON_ITEMS, EDITOR_PICK_ITEMS, SUBCATEGORY_ITEMS,
    STOREFRONT_ELEMENT_DETAILS,
    REGION_CATEGORY_SALES,
    WEEKLY_REVIEW_DATA,
    ETHNICITY_SCALES,
)

st.set_page_config(page_title="Storefront Management", layout="wide")

# ─── Week picker helpers ──────────────────────────────────────────────────────
BASE_SUNDAY = date(2026, 5, 11)

def _seeded_rand(seed: int) -> float:
    import math as _m
    x = _m.sin(seed + 1) * 10000
    return x - _m.floor(x)

def _week_multiplier(week_idx: int, slot: int) -> float:
    if week_idx == 0:
        return 1.0
    return 0.9 + _seeded_rand(week_idx * 23 + slot * 37) * 0.2

def _snap_sunday(d: date) -> date:
    wd = d.weekday()
    days_back = (wd + 1) % 7
    return d - timedelta(days=days_back)

# ─── Header + week picker ─────────────────────────────────────────────────────
st.title("Storefront Management")
st.caption("Banner performance across channels")

if "sf_week_start" not in st.session_state:
    st.session_state.sf_week_start = BASE_SUNDAY

col_w1, col_w2, _ = st.columns([2, 2, 4])
with col_w1:
    raw = st.date_input("Week Start", value=st.session_state.sf_week_start, key="sf_raw_date")
    snapped = _snap_sunday(raw)
    if snapped != st.session_state.sf_week_start:
        st.session_state.sf_week_start = snapped
        st.rerun()
    week_start = st.session_state.sf_week_start
    week_end   = week_start + timedelta(days=6)
with col_w2:
    st.date_input("Week End", value=week_end, disabled=True)

week_idx = (BASE_SUNDAY - week_start).days // 7
wm = _week_multiplier(week_idx, 0)

ethnicity = render_ethnicity_filter()
scale = get_scale(ethnicity)

st.divider()

# ─── Tab + pill selection ─────────────────────────────────────────────────────
if "sf_active_top" not in st.session_state:
    st.session_state.sf_active_top = "banners"
if "sf_active_pill" not in st.session_state:
    st.session_state.sf_active_pill = "carousel"
if "sf_selected_kpi" not in st.session_state:
    st.session_state.sf_selected_kpi = None

top_tab_labels = ["Banners", "Icons", "Editor's Pick", "Sub-category"]
top_tab_keys   = ["banners", "icons", "editors_pick", "subcategory"]
chosen_top = st.radio("Element Type", top_tab_labels, horizontal=True, key="sf_top_tab_radio", label_visibility="collapsed")
st.session_state.sf_active_top = top_tab_keys[top_tab_labels.index(chosen_top)]
active_top = st.session_state.sf_active_top

if active_top == "banners":
    pill_labels = ["Carousel", "Portal Top", "Pop-up"]
    pill_keys   = ["carousel", "portal_top", "popup"]
    chosen_pill = st.radio("Banner type", pill_labels, horizontal=True, key="sf_pill_radio", label_visibility="collapsed")
    st.session_state.sf_active_pill = pill_keys[pill_labels.index(chosen_pill)]

active_pill = st.session_state.sf_active_pill

# Map tab+pill → bannerTypeKPIs key and item list
_TAB_MAP = {
    ("banners",      "carousel"):   ("carousel",    CAROUSEL_ITEMS,   "Carousel Banner"),
    ("banners",      "portal_top"): ("portal_top",  PORTAL_TOP_ITEMS, "Portal Banner"),
    ("banners",      "popup"):      ("popup",        POPUP_ITEMS,      "Pop-up Banner"),
    ("icons",        "carousel"):   ("icons",        ICON_ITEMS,       "Category Icon"),
    ("editors_pick", "carousel"):   ("editors_pick", EDITOR_PICK_ITEMS,"Editor's Pick"),
    ("subcategory",  "carousel"):   ("subcategory",  SUBCATEGORY_ITEMS,"Sub-category Section"),
}
kpi_key, item_list, element_type_filter = _TAB_MAP.get(
    (active_top, active_pill if active_top == "banners" else "carousel"),
    ("carousel", CAROUSEL_ITEMS, "Carousel Banner"),
)

kpi_data = BANNER_TYPE_KPIS.get(kpi_key, {})

# ─── 8 KPI Cards ──────────────────────────────────────────────────────────────
_KPI_DEFS = [
    ("Total Clicks",      "totalClicks",      "totalClicksWoW",      scale["volume"],  lambda v: f"{v:,}"),
    ("Avg CTR",           "avgCTR",           "avgCTRWoW",           scale["ctr"],     lambda v: f"{v:.2f}%"),
    ("Registered Users",  "registeredUsers",  "registeredUsersWoW",  scale["volume"],  lambda v: f"{v:,}"),
    ("New Buyer",         "newBuyer",         "newBuyerWoW",         scale["volume"],  lambda v: f"{v:,}"),
    ("Dormant Buyer",     "dormantBuyer",     "dormantBuyerWoW",     scale["volume"],  lambda v: f"{v:,}"),
    ("Conv. Rate",        "conversionRate",   "conversionRateWoW",   scale["cvr"],     lambda v: f"{v:.1f}%"),
    ("Orders",            "orders",           "ordersWoW",           scale["volume"],  lambda v: f"{v:,}"),
    ("Booking $",         "booking",          "bookingWoW",          scale["revenue"], lambda v: f"${v:,}"),
]

cols_kpi = st.columns(4)
for i, (label, val_key, wow_key, s, fmt) in enumerate(_KPI_DEFS):
    raw_val = kpi_data.get(val_key, 0)
    raw_wow = kpi_data.get(wow_key, 0.0)
    scaled_val = round(raw_val * s * wm)
    is_active = st.session_state.sf_selected_kpi == val_key
    bg = "#e3f2fd" if is_active else "#f9f9f9"
    with cols_kpi[i % 4]:
        st.markdown(
            f"""<div style='background:{bg};border:1px solid #ccc;border-radius:8px;padding:10px;margin-bottom:6px'>
            <div style='font-size:12px;color:#666'>{label}</div>
            <div style='font-size:18px;font-weight:bold'>{fmt(scaled_val)}</div>
            <div style='color:{"#2e7d32" if raw_wow >= 0 else "#c62828"};font-size:11px'>{"▲" if raw_wow >= 0 else "▼"} {abs(raw_wow):.1f}% WoW</div>
            </div>""",
            unsafe_allow_html=True,
        )
        if st.button(f"Drill ▸", key=f"sf_kpi_{val_key}", use_container_width=True):
            st.session_state.sf_selected_kpi = val_key if st.session_state.sf_selected_kpi != val_key else None

if st.session_state.sf_selected_kpi and st.button("✕ Close Investigation", key="sf_close"):
    st.session_state.sf_selected_kpi = None

# ─── Investigation drill-down panel ──────────────────────────────────────────
if st.session_state.sf_selected_kpi:
    selected_kpi_label = next((d[0] for d in _KPI_DEFS if d[1] == st.session_state.sf_selected_kpi), "")
    st.markdown(f"### 🔍 Investigation: {selected_kpi_label} → {active_top.replace('_', ' ').title()}")
    st.caption(f"Storefront Management › {chosen_top} › {ethnicity}")

    # Filter element details by type and ethnicity
    details = [
        d for d in STOREFRONT_ELEMENT_DETAILS
        if d.get("elementType") == element_type_filter
        and (ethnicity == "Total" or d.get("ethnicity", "All") in ("All", ethnicity))
    ]

    if details:
        left_col, right_col = st.columns([4, 6])

        with left_col:
            st.markdown("**Element Performance**")
            df_details = pd.DataFrame(details)
            df_details["CTR"] = df_details["ctr"].apply(lambda v: f"{v:.2f}%")
            df_details["CTR Δ"] = df_details["ctrChange"].apply(lambda v: f"{v:+.1f}pp")
            df_details["Bookings"] = df_details["bookings"].apply(lambda v: f"{v:,}")
            df_details["Bkgs Δ"] = df_details["bookingChange"].apply(lambda v: f"{v:+.1f}%")
            st.dataframe(
                df_details[["elementName", "elementType", "CTR", "CTR Δ", "Bookings", "Bkgs Δ"]].rename(columns={"elementName": "Element", "elementType": "Type"}),
                hide_index=True, use_container_width=True,
            )

        with right_col:
            # Category sales by region chart
            cat_sales = [
                r for r in REGION_CATEGORY_SALES
                if ethnicity == "Total" or r.get("ethnicity", "All") in ("All", ethnicity)
            ]
            if cat_sales:
                df_cs = pd.DataFrame(cat_sales)
                # Aggregate by region
                df_agg = df_cs.groupby("region").agg(
                    currentSales=("currentSales", "sum"),
                    salesChange=("salesChange", "mean"),
                ).reset_index()
                df_agg = df_agg.sort_values("currentSales", ascending=True)
                df_agg["color"] = df_agg["salesChange"].apply(lambda v: "#2e7d32" if v >= 0 else "#c62828")

                fig_bar = go.Figure()
                fig_bar.add_trace(go.Bar(
                    y=df_agg["region"],
                    x=df_agg["currentSales"],
                    orientation="h",
                    marker_color=df_agg["color"].tolist(),
                    text=df_agg["salesChange"].apply(lambda v: f"{v:+.1f}%"),
                    textposition="outside",
                ))
                fig_bar.update_layout(title="Sales by Region", height=300, margin=dict(l=0, r=60, t=30, b=0))
                st.plotly_chart(fig_bar, use_container_width=True)

                # Declining categories chart
                df_decline = df_cs[df_cs["salesChange"] < 0].groupby("category").agg(
                    salesChange=("salesChange", "mean"),
                    currentSales=("currentSales", "sum"),
                ).reset_index().sort_values("salesChange").head(8)

                if not df_decline.empty:
                    fig_decline = go.Figure()
                    fig_decline.add_trace(go.Bar(
                        y=df_decline["category"],
                        x=df_decline["salesChange"],
                        orientation="h",
                        marker_color="#c62828",
                        text=df_decline["salesChange"].apply(lambda v: f"{v:.1f}%"),
                        textposition="outside",
                    ))
                    fig_decline.update_layout(title="Top Declining Categories", height=280, margin=dict(l=0, r=50, t=30, b=0))
                    st.plotly_chart(fig_decline, use_container_width=True)

st.divider()

# ─── Main element table ────────────────────────────────────────────────────────
st.subheader(f"{'Carousel' if active_top == 'banners' else chosen_top} — Elements")

def _item_table(items: list):
    rows = []
    for it in items:
        imps   = round(it["impressions"] * scale["volume"] * wm)
        clicks = round(it["clicks"]      * scale["volume"] * wm)
        ctr    = round(it["ctr"] * scale["ctr"], 2)
        ctr_color = "🟢" if ctr >= 8 else ("🟡" if ctr >= 6 else "")
        rows.append({
            "Pos": it["position"],
            "Name": it["name"],
            "Impressions": f"{imps:,}",
            "Clicks": f"{clicks:,}",
            "CTR%": f"{ctr_color} {ctr:.2f}%",
        })
    return pd.DataFrame(rows)

st.dataframe(_item_table(item_list), hide_index=True, use_container_width=True)

# ─── Top Performers & Underperformers ────────────────────────────────────────
top_data = WEEKLY_REVIEW_DATA.get("topPerformers", [])
under_data = WEEKLY_REVIEW_DATA.get("underperformers", [])

if top_data:
    st.subheader("Top Performers — CTR This Week")
    st.dataframe(pd.DataFrame(top_data), hide_index=True, use_container_width=True)

if under_data:
    st.subheader("Underperformers — Action Items")
    df_under = pd.DataFrame(under_data)
    st.dataframe(df_under, hide_index=True, use_container_width=True)

# ─── Region Performance Summary ───────────────────────────────────────────────
st.subheader("Region Performance Summary — Weekly Bookings")

region_data = WEEKLY_REVIEW_DATA.get("weeklyRegionData", [])
if region_data:
    df_reg = pd.DataFrame(region_data)
    if "bookings_cw" in df_reg.columns and "bookings_pw" in df_reg.columns:
        df_reg["CW Bookings"] = (df_reg["bookings_cw"] * scale["revenue"] * wm).round(0).astype(int)
        df_reg["WoW%"] = ((df_reg["bookings_cw"] - df_reg["bookings_pw"]) / df_reg["bookings_pw"] * 100).round(1)
        df_reg = df_reg.sort_values("CW Bookings", ascending=True)
        fig_reg = go.Figure()
        fig_reg.add_trace(go.Bar(
            y=df_reg["region"] if "region" in df_reg.columns else df_reg.index,
            x=df_reg["CW Bookings"],
            orientation="h",
            marker_color="#1565c0",
            text=df_reg["WoW%"].apply(lambda v: f"{v:+.1f}%"),
            textposition="outside",
        ))
        fig_reg.update_layout(height=320, margin=dict(l=0, r=60, t=0, b=0))
        st.plotly_chart(fig_reg, use_container_width=True)

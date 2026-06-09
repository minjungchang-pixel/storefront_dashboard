import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from datetime import date, timedelta
from data.mock_data import PROMOTION_PRODUCTS, PROMOTION_TREND_DATA, TOP_SELLING_SKUS_BY_ETHNICITY
from components.ethnicity_filter import render_ethnicity_filter

st.set_page_config(page_title="Promotion Tracking", layout="wide")

st.title("Promotion Tracking")

ethnicity = render_ethnicity_filter(label_overrides={"Total": "Company/Total"})

# ─── Week picker ──────────────────────────────────────────────────────────────
today = date(2026, 5, 18)
days_since_sunday = (today.weekday() + 1) % 7
default_sunday = today - timedelta(days=days_since_sunday)
selected_date = st.date_input("Select week", value=default_sunday)
wd = (selected_date.weekday() + 1) % 7
week_start = selected_date - timedelta(days=wd)
st.caption(f"Week of {week_start.strftime('%b %d, %Y')}")

st.divider()

# ─── KPI cards ────────────────────────────────────────────────────────────────
total_actual   = sum(p["actualBooking"]   for p in PROMOTION_PRODUCTS)
total_forecast = sum(p["forecastBooking"] for p in PROMOTION_PRODUCTS)
total_qty_act  = sum(p["actualQty"]       for p in PROMOTION_PRODUCTS)
total_qty_fct  = sum(p["forecastQty"]     for p in PROMOTION_PRODUCTS)
avg_gm_act     = round(sum(p["actualGM"]   for p in PROMOTION_PRODUCTS) / len(PROMOTION_PRODUCTS), 1)
avg_gm_fct     = round(sum(p["forecastGM"] for p in PROMOTION_PRODUCTS) / len(PROMOTION_PRODUCTS), 1)

def delta_pct(act, fct):
    return round((act - fct) / fct * 100, 1) if fct else 0.0

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Booking $",    f"${total_actual:,}",    delta=f"{delta_pct(total_actual, total_forecast):+.1f}% vs forecast")
col2.metric("Total Qty",          f"{total_qty_act:,}",    delta=f"{delta_pct(total_qty_act, total_qty_fct):+.1f}% vs forecast")
col3.metric("Avg Actual GM%",     f"{avg_gm_act:.1f}%",   delta=f"{avg_gm_act - avg_gm_fct:+.1f}pp vs forecast")
avg_atc = round(sum(p["firstATCPercent"] for p in PROMOTION_PRODUCTS) / len(PROMOTION_PRODUCTS), 2)
col4.metric("Avg 1st ATC%", f"{avg_atc:.2f}%")

st.divider()

# ─── Top Selling SKUs by Ethnicity ────────────────────────────────────────────
skus_eth = ethnicity if ethnicity in TOP_SELLING_SKUS_BY_ETHNICITY else "Total"
skus_title = f"Top Selling SKUs — {skus_eth}"

with st.expander(f"🟢 {skus_title}", expanded=True):
    sku_rows = TOP_SELLING_SKUS_BY_ETHNICITY.get(skus_eth, [])
    if sku_rows:
        df_sku = pd.DataFrame(sku_rows)
        df_sku["Rev $"] = df_sku["rev"].apply(lambda v: f"${v:,}")
        df_sku["Rev%"] = df_sku["revPercent"].apply(lambda v: f"{v:.1f}%")
        df_sku["PGM%"] = df_sku["pgm"].apply(lambda v: f"{v:.1f}%")
        df_sku["Pen%"] = df_sku["pen"].apply(lambda v: f"{v:.1f}%")
        df_sku["Weekly PA"] = df_sku["weeklyPA"].apply(lambda v: f"{v:.1f}")
        df_sku["i90 PA"] = df_sku["i90PA"].apply(lambda v: f"{v:.1f}")
        st.dataframe(
            df_sku[["sku", "productName", "division", "Rev $", "Rev%", "qty", "pgm", "buyers", "Pen%", "Weekly PA", "i90 PA"]].rename(columns={
                "sku": "SKU", "productName": "Product", "division": "Division",
                "qty": "Qty", "pgm": "PGM%", "buyers": "Buyers",
            }),
            hide_index=True, use_container_width=True,
        )

st.divider()

# ─── Product table ────────────────────────────────────────────────────────────
st.subheader("Promoted Products")

rows = []
for p in PROMOTION_PRODUCTS:
    under = p["actualBooking"] < p["forecastBooking"]
    high_atc = p["firstATCPercent"] > 0.8
    high_new = p["newUserPenPercent"] > 10
    flag = " ⚠️" if (under or high_atc or high_new) else ""
    rows.append({
        "Product ID":         p["productId"],
        "Product":            p["productTitle"] + flag,
        "Actual $":           p["actualBooking"],
        "Forecast $":         p["forecastBooking"],
        "Booking Δ%":         f"{delta_pct(p['actualBooking'], p['forecastBooking']):+.1f}%",
        "Actual Qty":         p["actualQty"],
        "Forecast Qty":       p["forecastQty"],
        "Actual GM%":         f"{p['actualGM']:.1f}%",
        "Forecast GM%":       f"{p['forecastGM']:.1f}%",
        "1st ATC%":           f"{p['firstATCPercent']:.2f}%",
        "1st ATC Cnt":        p["firstATCCount"],
        "New User Pen%":      f"{p['newUserPenPercent']:.1f}%",
    })

df = pd.DataFrame(rows)
st.dataframe(df, use_container_width=True, hide_index=True)
st.caption("⚠️ = Booking < forecast OR high 1st-ATC OR high new-user penetration")

st.divider()

# ─── 12-week trend charts ─────────────────────────────────────────────────────
st.subheader("12-Week Trends")
df_trend = pd.DataFrame(PROMOTION_TREND_DATA)

# Chart 1: Booking forecast vs actual
fig1 = go.Figure()
fig1.add_trace(go.Scatter(x=df_trend["week"], y=df_trend["bookingForecast"],
                          name="Forecast", line=dict(dash="dash", color="#9e9e9e")))
fig1.add_trace(go.Scatter(x=df_trend["week"], y=df_trend["bookingActual"],
                          name="Actual",   line=dict(color="#2e7d32")))
fig1.update_layout(title="Total Booking $ — Forecast vs Actual", height=300,
                   xaxis_title="Week", yaxis_title="Booking $")
st.plotly_chart(fig1, use_container_width=True)

# Chart 2: PGM%
fig2 = go.Figure()
fig2.add_trace(go.Scatter(x=df_trend["week"], y=df_trend["pgmForecast"],
                          name="PGM% Forecast", line=dict(dash="dash", color="#9e9e9e")))
fig2.add_trace(go.Scatter(x=df_trend["week"], y=df_trend["pgmActual"],
                          name="PGM% Actual",   line=dict(color="#1565c0")))
fig2.update_layout(title="PGM% — Forecast vs Actual", height=300,
                   xaxis_title="Week", yaxis_title="PGM%")
st.plotly_chart(fig2, use_container_width=True)

# Chart 3: Margin $
fig3 = go.Figure()
fig3.add_trace(go.Scatter(x=df_trend["week"], y=df_trend["marginForecast"],
                          name="Margin Forecast", line=dict(dash="dash", color="#9e9e9e")))
fig3.add_trace(go.Scatter(x=df_trend["week"], y=df_trend["marginActual"],
                          name="Margin Actual",   line=dict(color="#e65100")))
fig3.update_layout(title="Gross Margin $ — Forecast vs Actual", height=300,
                   xaxis_title="Week", yaxis_title="Margin $")
st.plotly_chart(fig3, use_container_width=True)

# Sayweee Dashboard (Python / Streamlit)

A Python + Streamlit rebuild of the `sayweee-dashboard` Next.js prototype.  
All pages, charts, and ethnicity-dimension filtering are functionally equivalent to the original.

## Pages

| Page | URL slug | Description |
|---|---|---|
| Home | `/` | Landing page with navigation guide |
| Booking Tracker | `1_Booking_Tracker` | 30-day KPIs, booking alerts, region/element drill-down |
| Weekly Review | `2_Weekly_Review` | Weekly KPIs by ethnicity, region/category/user breakdowns |
| Promotion Tracking | `3_Promotion_Tracking` | Forecast vs actual for 12 promoted SKUs, 12-week trend charts |
| Storefront Management | `4_Storefront_Management` | Banner/icon/picks element performance + top/under performers |
| Lifecycle Management | `5_Lifecycle_Management` | Email & App Push campaign metrics by user segment |

## Tech Stack

- **Python 3.11+**
- **Streamlit** — multi-page app framework
- **Plotly** — interactive charts
- **Pandas** — data manipulation

## Setup & Run

```bash
# Install dependencies
pip install -r requirements.txt

# Run the app
streamlit run app.py
```

Then open [http://localhost:8501](http://localhost:8501).

## Project Structure

```
sayweee-dashboard-py/
├── app.py                      # Entry point / home page
├── requirements.txt
├── data/
│   └── mock_data.py            # All mock data (ported from mockData.ts)
├── components/
│   └── ethnicity_filter.py     # Shared ethnicity radio filter + session_state
└── pages/
    ├── 1_Booking_Tracker.py
    ├── 2_Weekly_Review.py
    ├── 3_Promotion_Tracking.py
    ├── 4_Storefront_Management.py
    └── 5_Lifecycle_Management.py
```

## Notes

- Ethnicity scaling mirrors the original `ethnicityScales` from `lib/mockData.ts`.
- Data generation logic (`seededRand`, daily metrics, campaign metrics) is ported 1:1 from TypeScript.
- All data is static mock data — no backend or database required.

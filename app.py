import streamlit as st
from components.ethnicity_filter import init_ethnicity

st.set_page_config(
    page_title="Sayweee Dashboard",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded",
)

init_ethnicity()

st.title("Sayweee Storefront Dashboard")
st.markdown(
    """
    Welcome to the **Sayweee Storefront Management Dashboard**.

    Use the sidebar to navigate between pages:

    | Page | Description |
    |---|---|
    | **Booking Tracker** | Real-time booking alerts with region & element drill-down |
    | **Weekly Review** | Weekly KPIs, region/category/user breakdowns |
    | **Promotion Tracking** | Forecast vs actual for promoted SKUs |
    | **Storefront Management** | Banner, icon & element performance by ethnicity |
    | **Lifecycle Management** | Email & App Push campaign metrics by user segment |

    > All data is mock/demo data. Ethnicity filter on each page scales metrics by segment.
    """
)

from typing import Optional
import streamlit as st
from data.mock_data import ETHNICITIES, ETHNICITY_SCALES


def init_ethnicity():
    """Initialise ethnicity in session_state if not already set."""
    if "ethnicity" not in st.session_state:
        st.session_state.ethnicity = "Total"


def render_ethnicity_filter(label_overrides: Optional[dict] = None) -> str:
    """
    Render a horizontal radio bar for ethnicity selection.
    Returns the currently selected ethnicity string.
    label_overrides: optional dict mapping ethnicity key → display label
                     e.g. {"Total": "Company"} for weekly review page.
    """
    init_ethnicity()
    labels = []
    for e in ETHNICITIES:
        labels.append(label_overrides.get(e, e) if label_overrides else e)

    idx = ETHNICITIES.index(st.session_state.ethnicity)
    selected_label = st.radio(
        "Ethnicity",
        labels,
        index=idx,
        horizontal=True,
        label_visibility="collapsed",
    )
    selected_eth = ETHNICITIES[labels.index(selected_label)]
    st.session_state.ethnicity = selected_eth
    return selected_eth


def get_scale(ethnicity: Optional[str] = None) -> dict:
    """Return the scale dict for the given (or current session) ethnicity."""
    eth = ethnicity or st.session_state.get("ethnicity", "Total")
    return ETHNICITY_SCALES[eth]

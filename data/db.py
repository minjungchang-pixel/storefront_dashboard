"""
Database connection and query helpers for the Sayweee DuckDB cloud instance.

Usage pattern in any page:
    from data.db import query_df

    df = query_df("""
        SELECT order_day, SUM(sub_total) AS revenue
        FROM metrics.order_product
        WHERE order_day >= CURRENT_DATE - INTERVAL 30 DAY
        GROUP BY order_day
        ORDER BY order_day
    """)
    st.dataframe(df)

Connection is cached at the Streamlit resource level (shared across all reruns).
Query results are cached for `ttl` seconds (default 300 = 5 min) to avoid
hammering the DB on every interaction.
"""

import streamlit as st
import pandas as pd
import adbc_driver_flightsql.dbapi as adbc

_DB_URI = "grpc+tls://data-server.hqinfra.fremont.ca.usa.sayweee.it:31337"
_DB_KWARGS = {
    "username": "weee_data_team",
    "password": "weee123456",
    "adbc.flight.sql.client_option.tls_skip_verify": "true",
}


@st.cache_resource
def _get_connection():
    """
    Single shared connection, cached for the lifetime of the Streamlit server process.
    Re-created automatically if the server restarts.
    """
    return adbc.connect(_DB_URI, db_kwargs=_DB_KWARGS)


@st.cache_data(ttl=300, show_spinner="Fetching data...")
def query_df(sql: str) -> pd.DataFrame:
    """
    Execute SQL and return a pandas DataFrame.
    Results are cached for 5 minutes (ttl=300).
    Pass ttl=0 to always fetch fresh data.
    """
    conn = _get_connection()
    cursor = conn.cursor()
    cursor.execute(sql)
    arrow_table = cursor.fetch_arrow_table()
    cursor.close()
    return arrow_table.to_pandas()

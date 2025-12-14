import streamlit as st
from database import db
import pandas as pd
import plotly.express as px


@st.cache_data
def load_data_metadata():
    conn = db.get_connection()
    df = pd.read_sql_query("SELECT name, department, size_mb, row_count FROM datasets_metadata", conn)
    conn.close()
    return df


def render():
    st.title("Data Science & Metadata Dashboard")

    df = load_data_metadata()

    if df.empty:
        st.info("No dataset metadata found.")
        return

    # --- Metrics ---
    total_datasets = len(df)
    total_size_gb = df['size_mb'].sum() / 1024
    avg_rows = df['row_count'].mean()

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Datasets", total_datasets)
    col2.metric("Total Size (GB)", f"{total_size_gb:,.2f}")
    col3.metric("Avg. Row Count", f"{avg_rows:,.0f}")

    # --- Layout and Visuals ---
    col4, col5 = st.columns(2)

    with col4:
        # Chart 1: Datasets by Department
        dept_counts = df.groupby('department')['name'].count().reset_index(name='count')
        fig_dept = px.pie(dept_counts, values='count', names='department',
                          title='Datasets by Department')
        st.plotly_chart(fig_dept, use_container_width=True)

    with col5:
        # Chart 2: Largest Datasets
        df_top_size = df.sort_values(by='size_mb', ascending=False).head(10)
        fig_size = px.bar(df_top_size, x='name', y='size_mb',
                          title='Top 10 Largest Datasets (MB)', color='department')
        st.plotly_chart(fig_size, use_container_width=True)

    # --- Data Table ---
    st.subheader("Raw Dataset Metadata")
    st.dataframe(df, use_container_width=True)
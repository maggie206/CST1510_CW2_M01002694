import streamlit as st
from database import db
import pandas as pd
import plotly.express as px


@st.cache_data
def load_it_tickets():
    conn = db.get_connection()
    df = pd.read_sql_query("SELECT agent_name, status, resolution_time_hours FROM it_tickets", conn)
    conn.close()
    return df


def render():
    st.title("IT Operations Dashboard")

    df = load_it_tickets()

    if df.empty:
        st.info("No IT ticket data found.")
        return

    # --- Metrics ---
    total_tickets = len(df)
    open_tickets = df[df['status'] == 'Open']['status'].count()
    avg_resolution = df['resolution_time_hours'].mean()

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Tickets", total_tickets)
    col2.metric("Open Tickets", open_tickets)
    col3.metric("Avg. Resolution (Hours)", f"{avg_resolution:.1f}")

    # --- Layout and Visuals ---
    col4, col5 = st.columns(2)

    with col4:
        # Chart 1: Tickets by Status
        status_counts = df.groupby('status')['status'].count().reset_index(name='count')
        fig_status = px.bar(status_counts, x='status', y='count',
                            title='Ticket Volume by Status', color='status')
        st.plotly_chart(fig_status, use_container_width=True)

    with col5:
        # Chart 2: Resolution Time by Agent
        agent_res_time = df.groupby('agent_name')['resolution_time_hours'].mean().reset_index(name='avg_time')
        agent_res_time = agent_res_time.sort_values(by='avg_time', ascending=False).head(5)
        fig_agent = px.bar(agent_res_time, x='agent_name', y='avg_time',
                           title='Top 5 Agents (Avg. Resolution Time)', color='agent_name')
        st.plotly_chart(fig_agent, use_container_width=True)

    # --- Data Table ---
    st.subheader("Raw IT Ticket Data")
    st.dataframe(df, use_container_width=True)
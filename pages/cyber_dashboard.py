import streamlit as st
from database import db
import pandas as pd
import plotly.express as px


@st.cache_data
def load_cyber_data():
    conn = db.get_connection()
    df = pd.read_sql_query("SELECT id, date, category, resolution_time_days, status FROM cyber_incidents", conn)
    conn.close()

    if df.empty:
        return pd.DataFrame(), pd.DataFrame()  # Return empty DataFrames if no data

    df['incident_count'] = 1

    # Calculate averages for AI Advisor
    avg_res_time = df.groupby('category')['resolution_time_days'].mean().reset_index()

    return df, avg_res_time


def render():
    st.title("Cyber Security Incident Dashboard")

    df, avg_res_time = load_cyber_data()

    if df.empty:
        st.info("No cyber incident data found. Please use the 'Create New Incident' form below to add data.")
        return

    # --- Layout and Visuals ---
    col1, col2 = st.columns(2)

    with col1:
        # Chart 1: Incidents by Category
        category_counts = df.groupby('category')['incident_count'].sum().reset_index()
        fig_cat = px.bar(category_counts, x='category', y='incident_count',
                         title='Incident Volume by Category', color='category')
        st.plotly_chart(fig_cat, use_container_width=True)

    with col2:
        # Chart 2: Average Resolution Time by Category
        fig_time = px.bar(avg_res_time, x='category', y='resolution_time_days',
                          title='Avg. Resolution Time (Days)', color='resolution_time_days')
        st.plotly_chart(fig_time, use_container_width=True)

    # --- INCIDENT MANAGEMENT (CRUD) ---
    st.divider()
    st.header("Incident Management")

    # Prepare list for Select Boxes (Update and Delete)
    incident_list = df[['id', 'category', 'date']].copy()
    incident_list['display'] = incident_list['id'].astype(str) + " - " + incident_list['category'] + " (" + \
                               incident_list['date'] + ")"

    if incident_list.empty:
        st.warning("No incidents available to Update or Delete. Please create one first.")
        # Only show Create form if the list is empty
        incident_ids = []
    else:
        incident_ids = incident_list['id'].tolist()

    # --- CRUD: CREATE Operation ---
    with st.expander("Create New Incident"):
        with st.form("new_incident_form"):
            # The database helper function now expects 4 arguments (including status)
            new_date = st.date_input("Date")
            new_category = st.selectbox("Category", options=['Phishing', 'Malware', 'Data Leak', 'DDoS'])
            new_res_time = st.number_input("Resolution Time (Days)", min_value=1, max_value=365, value=7)
            submitted = st.form_submit_button("Submit New Incident")

            if submitted:
                # Default status to Open
                db.create_incident(str(new_date), new_category, int(new_res_time), "Open")
                st.success(f"Incident '{new_category}' created successfully!")
                st.rerun()

    if incident_ids:
        # --- CRUD: UPDATE Operation ---
        with st.expander("Update Existing Incident"):
            with st.form("update_incident_form"):
                incident_to_update_id = st.selectbox(
                    "Select Incident ID to Update",
                    options=incident_ids,
                    format_func=lambda x: incident_list[incident_list['id'] == x]['display'].iloc[0],
                    key='update_select'
                )

                # Find the currently selected incident's data
                current_incident = df[df['id'] == incident_to_update_id].iloc[0]

                updated_category = st.selectbox(
                    "New Category",
                    options=['Phishing', 'Malware', 'Data Leak', 'DDoS'],
                    index=['Phishing', 'Malware', 'Data Leak', 'DDoS'].index(current_incident['category'])
                )

                updated_res_time = st.number_input(
                    "New Resolution Time (Days)",
                    min_value=1, max_value=365,
                    value=int(current_incident['resolution_time_days'])
                )

                update_submitted = st.form_submit_button("Update Incident")

                if update_submitted:
                    db.update_incident(
                        incident_to_update_id,
                        updated_category,
                        int(updated_res_time)
                    )
                    st.success(f"Incident ID {incident_to_update_id} updated successfully!")
                    st.rerun()

        # --- CRUD: DELETE Operation ---
        with st.expander("Delete Existing Incident"):
            incident_to_delete = st.selectbox(
                "Select Incident to Delete",
                options=incident_ids,
                format_func=lambda x: incident_list[incident_list['id'] == x]['display'].iloc[0],
                key='delete_select'
            )

            if st.button(f"Delete Incident ID {incident_to_delete}", key='delete_btn'):
                db.delete_incident(incident_to_delete)
                st.warning(f"Incident ID {incident_to_delete} deleted.")
                st.rerun()

    # Data Table for details (R in CRUD)
    st.subheader("Raw Incident Data")
    st.dataframe(df[['id', 'date', 'category', 'resolution_time_days', 'status']], use_container_width=True)

    # --- AI ASSISTANT: CYBER INCIDENT ADVISOR ---
    st.divider()
    st.subheader("Cyber Incident AI Advisor")

    if "cyber_messages" not in st.session_state:
        st.session_state.cyber_messages = []

    for message in st.session_state.cyber_messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    if prompt := st.chat_input("Ask for incident mitigation advice...", key="cyber_ai_prompt"):
        st.session_state.cyber_messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            if not avg_res_time.empty:
                # Insight: Find the category with max avg resolution time
                bottleneck = avg_res_time.loc[avg_res_time['resolution_time_days'].idxmax()]

                ai_reply = f"**[AI Simulation]**: The primary bottleneck is the **'{bottleneck['category']}'** category, which takes **{bottleneck['resolution_time_days']:.1f} days** to resolve on average. Recommendation: Implement specialized training and automated triage procedures specifically for **{bottleneck['category']}** incidents to reduce time-to-closure by at least 25%."
            else:
                ai_reply = "**[AI Simulation]**: I recommend creating your first incident to analyze the resolution times and provide actionable advice."

            st.markdown(ai_reply)
            st.session_state.cyber_messages.append({"role": "assistant", "content": ai_reply})
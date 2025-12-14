from database import db
import random
import pandas as pd
import os


def load_data_from_csv():
    print("Creating tables...")
    db.create_tables()

    # --- Load Cyber Incidents Data (Domain 1) ---
    print("Loading Cyber data from CSV...")
    try:
        df_cyber = pd.read_csv("data/cyber_incidents (1).csv")
    except FileNotFoundError:
        print("Error: data/cyber_incidents (1).csv not found. Aborting data load.")
        return

    # Transformations
    df_cyber['date'] = pd.to_datetime(df_cyber['timestamp']).dt.strftime('%Y-%m-%d')
    df_cyber['resolution_time_days'] = [random.randint(1, 30) for _ in range(len(df_cyber))]

    conn_cyber = db.get_connection()
    for index, row in df_cyber.iterrows():
        # Inserting status column value (row['status'])
        conn_cyber.execute(
            "INSERT INTO cyber_incidents (date, category, resolution_time_days, status) VALUES (?, ?, ?, ?)",
            (row['date'], row['category'], row['resolution_time_days'], row['status'])
        )
    conn_cyber.commit()
    conn_cyber.close()

    # --- Load Data Science Metadata (Domain 2) ---
    print("Loading Data Science metadata from CSV...")
    try:
        df_data = pd.read_csv("data/datasets_metadata.csv")
    except FileNotFoundError:
        print("Error: data/datasets_metadata.csv not found. Aborting data load.")
        return

    # Transformations
    df_data = df_data.rename(columns={'rows': 'row_count', 'uploaded_by': 'department'})
    df_data['size_mb'] = df_data['row_count'] * random.uniform(0.001, 0.005)

    conn_data = db.get_connection()
    for index, row in df_data.iterrows():
        conn_data.execute(
            "INSERT INTO datasets_metadata (name, department, size_mb, row_count) VALUES (?, ?, ?, ?)",
            (row['name'], row['department'], row['size_mb'], row['row_count'])
        )
    conn_data.commit()
    conn_data.close()

    # --- Load IT Operations Data (Domain 3 ) ---
    print("Loading IT Operations data from CSV...")
    try:
        df_it = pd.read_csv("data/it_tickets.csv")
    except FileNotFoundError:
        print("Error: data/it_tickets.csv not found. Aborting data load.")
        return

    # Transformations
    df_it = df_it.rename(columns={'assigned_to': 'agent_name'})

    conn_it = db.get_connection()
    for index, row in df_it.iterrows():
        conn_it.execute(
            "INSERT INTO it_tickets (agent_name, status, resolution_time_hours) VALUES (?, ?, ?)",
            (row['agent_name'], row['status'], row['resolution_time_hours'])
        )
    conn_it.commit()
    conn_it.close()

    print("Setup Complete!")


# --- Execution Start ---
db_path = "project_data.db"
if os.path.exists(db_path):
    os.remove(db_path)

load_data_from_csv()
import sqlite3
import re

DB_NAME = "project_data.db"


class DatabaseManager:
    def __init__(self):
        self.db_name = DB_NAME

    def get_connection(self):
        return sqlite3.connect(self.db_name)

    def create_tables(self):
        #Creates all necessary tables if they don't exist.
        conn = self.get_connection()

        # 1. Cyber Incidents Table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS cyber_incidents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT,
                category TEXT,
                resolution_time_days INTEGER,
                status TEXT
            )
        """)

        # 2. Datasets Metadata Table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS datasets_metadata (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                department TEXT,
                size_mb REAL,
                row_count INTEGER
            )
        """)

        # 3. IT Tickets Table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS it_tickets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                agent_name TEXT,
                status TEXT,
                resolution_time_hours REAL
            )
        """)

        conn.commit()
        conn.close()

    # --- CRUD Operations for Cyber Dashboard ---
    def create_incident(self, date, category, res_time, status="Open"):
        """Creates a new cyber incident record (C in CRUD)."""
        conn = self.get_connection()
        conn.execute("INSERT INTO cyber_incidents (date, category, resolution_time_days, status) VALUES (?, ?, ?, ?)",
                     (date, category, res_time, status))
        conn.commit()
        conn.close()

    def update_incident(self, incident_id, category, res_time):
        #Updates the category and resolution time of an existing cyber incident (U in CRUD).
        conn = self.get_connection()
        conn.execute(
            "UPDATE cyber_incidents SET category=?, resolution_time_days=? WHERE id=?",
            (category, res_time, incident_id)
        )
        conn.commit()
        conn.close()

    def delete_incident(self, incident_id):
        #Deletes a cyber incident record by ID (D in CRUD).
        conn = self.get_connection()
        conn.execute("DELETE FROM cyber_incidents WHERE id=?", (incident_id,))
        conn.commit()
        conn.close()

    # --- SIMULATED LOGIN ---

    def simulate_login(self, username, password):
        #Simulates a login validation based on predetermined rules.

        #Username length
        if not (4 <= len(username) <= 15):
            return False, "Username must be between 4 and 15 characters."

        #Password length
        if len(password) < 8:
            return False, "Password must be at least 8 characters long."

        #Password contains a symbol
        symbols = "!@#$%^&*"
        if not any(char in symbols for char in password):
            return False, f"Password must contain one of these symbols: {symbols}"

        #Password contains a digit
        if not any(char.isdigit() for char in password):
            return False, "Password must contain at least one digit."

        #If all checks pass, simulate successful login as 'Admin' role
        return True, "Admin"

db = DatabaseManager()


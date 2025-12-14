import pandas as pd
from database import db

class SecurityIncident:
    #Handles logic for the Cybersecurity Domain
    @staticmethod
    def get_all_incidents():
        conn = db.get_connection()
        # Read directly into a DataFrame
        df = pd.read_sql("SELECT * FROM cyber_incidents", conn)
        conn.close()
        return df

class DatasetMetadata:
    #Handles logic for the Data Science Domain
    @staticmethod
    def get_all_datasets():
        conn = db.get_connection()
        # Read directly into a DataFrame
        df = pd.read_sql("SELECT * FROM datasets_metadata", conn)
        conn.close()
        return df

class ITTicket:
    #Handles logic for the IT Operations Domain
    @staticmethod
    def get_all_tickets():
        conn = db.get_connection()
        # Read directly into a DataFrame (Week 1/2)
        df = pd.read_sql("SELECT * FROM it_tickets", conn)
        conn.close()
        return df
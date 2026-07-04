import psycopg2
import pandas as pd
import streamlit as st

@st.cache_resource
def get_connection():
    conn = psycopg2.connect(
        host="localhost",
        database="international_debt_db",
        user="postgres",
        password="aparna"
    )
    return conn

@st.cache_data
def run_query(query):
    conn = get_connection()
    df = pd.read_sql(query, conn)
    return df
# database_module.py
import os
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError
import pandas as pd
from dotenv import load_dotenv
import streamlit as st

load_dotenv()

DB_SERVER = os.environ.get("DATABASE_SERVER")
DB_NAME = os.environ.get("DATABASE_NAME")
DB_USER = os.environ.get("DATABASE_USER")
DB_PASSWORD = os.environ.get("DATABASE_PASSWORD")
CONNECTION_STRING = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_SERVER}/{DB_NAME}"

def create_db_engine(connection_string):
    """Creates a database engine."""
    try:
        engine = create_engine(connection_string)
        engine.connect().close()  # Test connection
        return engine
    except SQLAlchemyError as e:
        print(f"Error connecting to the database: {e}")
        raise

@st.cache_resource
def get_db_engine():
    """Retrieves a cached database engine."""
    return create_db_engine(CONNECTION_STRING)

def execute_sql_query(sql_query, engine):
    """Executes an SQL query and returns the result as markdown."""
    try:
        with engine.connect() as connection:
            result = connection.execute(text(sql_query))
            if result.returns_rows:
                df = pd.DataFrame(result.fetchall(), columns=result.keys())
                return df.to_markdown(index=False)
            else:
                return "Query executed successfully, but no data returned."
    except SQLAlchemyError as e:
        return f"Error executing SQL query: {e}"
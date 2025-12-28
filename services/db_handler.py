import pandas as pd
from sqlalchemy import create_engine, text, inspect

from config.config import settings

# Create the SQLAlchemy engine
engine = create_engine(settings.database_url)

def save_to_postgres(dataframes):
    """
    Wipes the current schema and saves a dictionary of DataFrames to PostgreSQL.
    The dictionary keys are used as table names.
    """
    with engine.begin() as connection:
        # Recreate the public schema for a clean slate (The "Nuclear" option)
        connection.execute(text("DROP SCHEMA public CASCADE;"))
        connection.execute(text("CREATE SCHEMA public;"))

        for table_name, df in dataframes.items():
            # Standardize names to lowercase for Postgres compatibility
            safe_name = table_name.lower()
            df.to_sql(
                name=safe_name,
                con=connection,
                if_exists='replace',
                index=False
            )

def get_db_schema():
    """
    Reads the actual tables and columns from the database.
    This provides the LLM with the context needed to write accurate SQL.
    """
    try:
        inspector = inspect(engine)
        schema_info = []
        table_names = inspector.get_table_names()

        if not table_names:
            return ""

        for table in table_names:
            columns = inspector.get_columns(table)
            col_details = [f"{col['name']} ({col['type']})" for col in columns]
            schema_info.append(f"Table {table}: {', '.join(col_details)}")

        return "\n".join(schema_info)
    except Exception as e:
        # Return empty string or error so the app doesn't crash
        return f"Database not yet initialized: {str(e)}"

def execute_sql_query(query):
    """
    Executes a SQL SELECT query and returns results as a DataFrame.
    """
    try:
        with engine.connect() as connection:
            return pd.read_sql(text(query), connection)
    except Exception as e:
        return f"SQL Error: {str(e)}"

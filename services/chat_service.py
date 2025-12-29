import streamlit as st
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import io

from services.llm_handler import generate_sql_query
from services.db_handler import execute_sql_query, get_db_schema

def _display_seaborn_chart(df: pd.DataFrame, chart_meta: dict):
    """
    Renders a Seaborn chart based on AI instructions and returns the buffer.
    """
    try:
        plt.figure(figsize=(10, 5))
        sns.set_theme(style="darkgrid")

        chart_type = chart_meta.get("chart_type")
        x, y = chart_meta.get("x"), chart_meta.get("y")

        if chart_type == "bar":
            sns.barplot(data=df, x=x, y=y)
        elif chart_type == "line":
            sns.lineplot(data=df, x=x, y=y)
        elif chart_type == "scatter":
            sns.scatterplot(data=df, x=x, y=y)

        plt.title(chart_meta.get("title", "Data Visualization"))
        plt.xticks(rotation=45)

        buf = io.BytesIO()
        plt.savefig(buf, format="png", bbox_inches='tight')
        buf.seek(0)
        plt.close()
        return buf
    except Exception as e:
        st.error(f"Visualization error: {e}")
        return None

def process_user_question(user_question: str, ddl_schema: str):
    """
    Processes a user's question, generates SQL, executes it, and prepares results.
    """
    db_context = get_db_schema() or ddl_schema
    if not db_context:
        # Changed to return a dict with error for app.py to handle
        return {"error": "Please upload a DDL schema or generate data first."}

    ai_response = generate_sql_query(user_question, db_context)

    if "error" in ai_response:
        return {"error": ai_response["error"]}

    sql_query = ai_response.get("query")

    if not sql_query:
        return {"error": "Sorry, I couldn't generate a SQL query for that request."}

    try:
        query_results = execute_sql_query(sql_query)
        if isinstance(query_results, pd.DataFrame):
            
            result_message = {
                "role": "assistant",
                "content": "Here are the results:",
                "sql": sql_query,
                "df": query_results
            }

            if ai_response.get("visualize"):
                chart_buffer = _display_seaborn_chart(query_results, ai_response)
                if chart_buffer:
                    result_message["chart"] = chart_buffer
            
            return {"success": True, "message": result_message}
        else:
            return {"error": f"Query execution failed: {query_results}", "sql": sql_query}
    except Exception as e:
        return {"error": f"A database error occurred: {e}", "sql": sql_query}

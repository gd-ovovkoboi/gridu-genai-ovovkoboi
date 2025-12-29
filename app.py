import streamlit as st

from config.config import settings
from services.data_generation_service import generate_synthetic_data, refine_and_regenerate_data, persist_data_to_db
from services.chat_service import process_user_question
from ui.ui_components import render_chat_message

# --- Page Configuration ---
st.set_page_config(page_title="GridU | GenAI Data Platform", layout="wide", page_icon="🏗️")

# --- Session State Initialization ---
if 'dataframes' not in st.session_state:
    st.session_state.dataframes = {}
if 'script' not in st.session_state:
    st.session_state.script = ""
if 'messages' not in st.session_state:
    st.session_state.messages = []
if 'ddl_schema' not in st.session_state:
    st.session_state.ddl_schema = ""

# --- UI Layout ---
st.title("🏗️ GridU GenAI Course: AI Data Generation and Retrieval Tool")

gen_tab, chat_tab = st.tabs(["Data Generation", "Talk to your Data"])

# --- TAB 1: DATA GENERATION ---
with gen_tab:
    col_config, col_preview = st.columns([1, 2])

    with col_config:
        st.subheader("1. Configuration")
        uploaded_file = st.file_uploader("Upload DDL Schema", type=['sql', 'ddl'])

        row_count = st.number_input("Rows per Table", 1, 10000, 100)
        temp = st.slider("LLM Temperature", 0.0, 1.0, settings.DEFAULT_LLM_TEMPERATURE)

        if st.button("🚀 Generate Data", type="primary"):
            if uploaded_file:
                st.session_state.ddl_schema = uploaded_file.getvalue().decode("utf-8")
                with st.spinner("Generating data..."):
                    dataframes, script, status_message = \
                        generate_synthetic_data(st.session_state.ddl_schema, row_count, temp)
                    
                    if status_message == "success":
                        st.session_state.dataframes = dataframes
                        st.session_state.script = script
                        st.success("Data generated successfully!")
                    else:
                        st.error(status_message)
                        st.session_state.script = ""
            else:
                st.error("Please upload a DDL file.")

    with col_preview:
        if st.session_state.dataframes:
            st.subheader("2. Preview & Refine")
            table_to_view = st.selectbox("Select Table to Preview", options=list(st.session_state.dataframes.keys()))
            st.dataframe(st.session_state.dataframes[table_to_view], height=300)

            st.subheader("3. Script Evolution")
            feedback = st.text_input("Refinement instructions (e.g., 'add a new column named `is_active` to the users table')", key="feedback_input")
            if st.button("Submit Refinement"):
                if feedback:
                    with st.spinner("Refining script and regenerating data..."):
                        dataframes, script, status_message = \
                            refine_and_regenerate_data(st.session_state.script, feedback, row_count)
                        
                        if status_message == "success":
                            st.session_state.dataframes = dataframes
                            st.session_state.script = script
                            st.success("Script refactored and data regenerated!")
                        else:
                            st.error(status_message)
                            st.session_state.script = ""
                else:
                    st.warning("Please provide refinement instructions.")


            st.subheader("4. Persistence")
            if st.button("💾 Save to PostgreSQL"):
                with st.spinner("Saving data to PostgreSQL..."):
                    status_message = persist_data_to_db(st.session_state.dataframes)
                    if status_message == "success":
                        st.success("Data successfully persisted to Postgres!")
                    else:
                        st.error(status_message)

# --- TAB 2: TALK TO YOUR DATA ---
with chat_tab:
    st.subheader("Chat with your Database")

    chat_container = st.container(height=600)

    with chat_container:
        for msg in st.session_state.messages:
            render_chat_message(msg)

    if user_input := st.chat_input("How many users were created last week?"):
        st.session_state.messages.append({"role": "user", "content": user_input})

        with chat_container:
            with st.chat_message("user"):
                st.markdown(user_input)

        with chat_container:
            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    result = process_user_question(user_input, st.session_state.ddl_schema)
                    if result.get("error"):
                        st.error(result["error"])
                        assistant_message = {"role": "assistant", "content": result["error"]}
                        if result.get("sql"):
                            assistant_message["sql"] = result["sql"]
                        st.session_state.messages.append(assistant_message)
                    elif result.get("success"):
                        st.session_state.messages.append(result["message"])
                st.rerun()

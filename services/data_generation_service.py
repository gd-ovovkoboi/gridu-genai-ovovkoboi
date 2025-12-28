import pandas as pd
import json
import re
from faker import Faker
import datetime
import random

from services.llm_handler import generate_in_memory_script, refactor_script, LLM_EMPTY_SCRIPT_ERROR_MESSAGE
from services.db_handler import save_to_postgres

# --- Constants for Data Generation Service ---
SCRIPT_GENERATION_FAILED_MESSAGE = "Error: Script generation failed or resulted in an empty script."
REFINED_SCRIPT_GENERATION_FAILED_MESSAGE = "Error: Refined script generation failed or resulted in an empty script."


def _extract_script_from_json(raw_str: str) -> str:
    """Parses JSON response and extracts the Python script."""
    try:
        clean = re.sub(r"```json\n?|```python\n?|```", "", raw_str).strip()
        data = json.loads(clean)
        return data.get("script", "")
    except Exception:
        return ""

def _process_and_execute_script(full_raw_response: str, failure_message: str, row_count: int = None) -> tuple[dict[str, pd.DataFrame], str, str]:
    """
    Processes the raw LLM response, extracts the script, and executes it.
    Returns dataframes, the extracted script, and a status message.
    """
    script = ""
    dataframes = {}
    status_message = ""

    try:
        response_json = json.loads(full_raw_response)
        if "error" in response_json:
            status_message = response_json["error"]
        else:
            script = _extract_script_from_json(full_raw_response)
            if not script:
                status_message = LLM_EMPTY_SCRIPT_ERROR_MESSAGE
    except json.JSONDecodeError:
        script = _extract_script_from_json(full_raw_response)
        if not script:
            status_message = LLM_EMPTY_SCRIPT_ERROR_MESSAGE

    if script and not status_message: # Only proceed if script is valid and no prior error
        try:
            fake = Faker()
            namespace = {
                'pd': pd,
                'Faker': Faker,
                'datetime': datetime,
                'random': random,
                'fake': fake
            }
            if row_count is not None:
                namespace['num_rows'] = row_count # Add num_rows to the namespace
            locals_dict = {}
            exec(script, namespace, locals_dict)
            dataframes = locals_dict.get('dataframes', {})
            status_message = "success"
        except Exception as e:
            status_message = f"Execution Error: {e}"
    elif not status_message: # If script is empty but no explicit error from LLM
        status_message = failure_message

    return dataframes, script, status_message


def generate_synthetic_data(ddl_schema: str, row_count: int, temperature: float) -> tuple[dict[str, pd.DataFrame], str, str]:
    """
    Generates synthetic data based on DDL schema and returns dataframes, the script, and a status message.
    """
    full_raw_response = ""
    
    for chunk in generate_in_memory_script(ddl_schema, f"Generate {row_count} rows.", temperature):
        full_raw_response += chunk

    return _process_and_execute_script(full_raw_response, SCRIPT_GENERATION_FAILED_MESSAGE, row_count=row_count)

def refine_and_regenerate_data(existing_script: str, feedback: str, row_count: int) -> tuple[dict[str, pd.DataFrame], str, str]:
    """
    Refines an existing script based on feedback and regenerates data.
    Returns dataframes, the refined script, and a status message.
    """
    full_raw_response = ""

    for chunk in refactor_script(existing_script, feedback):
        full_raw_response += chunk

    return _process_and_execute_script(full_raw_response, REFINED_SCRIPT_GENERATION_FAILED_MESSAGE, row_count=row_count)

def persist_data_to_db(dataframes: dict[str, pd.DataFrame]) -> str:
    """
    Saves generated dataframes to the PostgreSQL database.
    Returns a status message.
    """
    try:
        save_to_postgres(dataframes)
        return "success"
    except Exception as e:
        return f"Database Error: {e}"

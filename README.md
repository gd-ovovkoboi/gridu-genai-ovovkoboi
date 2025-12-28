# GridU GenAI Course: AI Data Generation and Retrieval Tool

## Description
This project is a GenAI-powered platform designed for generating synthetic data from DDL (Data Definition Language) schemas and interacting with that data using natural language. It leverages Google Gemini for AI capabilities, Streamlit for the user interface, and PostgreSQL for data persistence.

## Features

### 1. Synthetic Data Generation
*   **DDL Schema Upload**: Users can upload `.sql` or `.ddl` files containing their database schema.
*   **Configurable Generation**: Specify the number of rows to generate per table and adjust the LLM's temperature for creativity.
*   **LLM-Powered Scripting**: An integrated LLM (Google Gemini) analyzes the DDL schema, understands foreign key relationships, and generates a Python script using `pandas` and `Faker` to create synthetic data. The script ensures topological order for data generation (parent tables before child tables).
*   **Data Preview**: Preview the generated synthetic data in a Streamlit DataFrame for each table.
*   **Script Refinement**: Provide natural language feedback to the LLM to refine the generated Python script and regenerate data. This allows for iterative improvement of the synthetic data.
*   **PostgreSQL Persistence**: Save the generated synthetic data directly to a PostgreSQL database. The application handles schema wiping and recreation for a clean slate on each save.

### 2. Natural Language Data Interaction ("Talk to your Data")
*   **Chat Interface**: Interact with your persisted data using a chat-like interface.
*   **SQL Query Generation**: The LLM translates natural language questions into SQL queries based on the current database schema.
*   **Query Execution**: Execute the generated SQL queries against the PostgreSQL database.
*   **Results Display**: View query results in a Streamlit DataFrame.
*   **Data Visualization**: For suitable queries, the LLM can suggest and the application can render basic data visualizations (bar, line, scatter charts) using `seaborn` and `matplotlib`.
*   **LLM Guardrails**: Implements prompt injection and topic-based guardrails to ensure secure and relevant interactions with the LLM.
*   **LangFuse Tracing**: Integrates LangFuse for observability and tracing of LLM calls, aiding in debugging and performance monitoring.

## Architecture and Components

The project is structured into several key components:

*   `app.py`: The main Streamlit application file, orchestrating the UI and calling various services.
*   `services/`: Contains the core business logic and integrations.
    *   `data_generation_service.py`: Handles the workflow for synthetic data generation, including script execution and data refinement.
    *   `llm_handler.py`: Manages all interactions with the Google Gemini LLM, including prompt construction, response parsing, guardrails, and LangFuse tracing.
    *   `db_handler.py`: Provides functionalities for interacting with the PostgreSQL database, such as saving DataFrames and retrieving the database schema.
    *   `chat_service.py`: Processes user questions in the chat interface, generates SQL, executes queries, and handles data visualization.
*   `config/`:
    *   `config.py`: Defines application settings, including LLM API keys, database credentials, and default parameters, loaded from a `.env` file using `pydantic-settings`.
*   `ui/`:
    *   `ui_components.py`: Contains reusable Streamlit UI components, such as rendering chat messages.
*   `pyproject.toml`: Specifies project dependencies and metadata.
*   `Dockerfile`: Defines the Docker image for the application.
*   `docker-compose.yml`: Orchestrates the application and a PostgreSQL database for easy local deployment.

## Setup and How to Run

### Prerequisites
*   Python 3.12+
*   Docker (recommended for easy PostgreSQL setup)
*   A Google Gemini API Key
*   LangFuse API Keys (Public, Secret, Host) if you wish to use LangFuse tracing.

### 1. Environment Variables

Create a `.env` file in the project root based on `.env.example`:

```ini
# .env.example
GEMINI_API_KEY="YOUR_GEMINI_API_KEY"

POSTGRES_USER="user"
POSTGRES_PASSWORD="password"
POSTGRES_HOST="localhost" # or the service name if using docker-compose (e.g., "db")
POSTGRES_PORT="5432"
POSTGRES_DB="mydatabase"

LANGFUSE_PUBLIC_KEY="YOUR_LANGFUSE_PUBLIC_KEY"
LANGFUSE_SECRET_KEY="YOUR_LANGFUSE_SECRET_KEY"
LANGFUSE_BASE_URL="YOUR_LANGFUSE_HOST" # e.g., "https://cloud.langfuse.com"
```
**Note**: If running with `docker-compose`, set `POSTGRES_HOST` to `db`.

### 2. Installation

It's recommended to use `uv` for dependency management.

```bash
# Install uv if you don't have it
pip install uv

# Install dependencies
uv pip install -r requirements.txt
```

### 3. Running the Application

#### Option A: Local Development (without Docker Compose for app)

1.  Ensure PostgreSQL is running locally (e.g., via `docker run --name some-postgres -e POSTGRES_PASSWORD=password -p 5432:5432 -d postgres`).
2.  Run the Streamlit application:
    ```bash
    streamlit run app.py
    ```
    The application will open in your web browser.

#### Option B: Using Docker Compose (Recommended for full setup)

This will set up both the Streamlit application and a PostgreSQL database.

1.  Build and run the Docker containers:
    ```bash
    docker-compose up --build
    ```
2.  Open your web browser and navigate to `http://localhost:8501`.

## Usage Guide

### Tab 1: Data Generation

1.  **Upload DDL Schema**: Click "Upload DDL Schema" and select your `.sql`, `.ddl`, or `.txt` file.
2.  **Configure Generation**:
    *   Set "Rows per Table" to specify how many synthetic records you want for each table.
    *   Adjust "LLM Temperature" (0.0 to 1.0) to control the creativity of the data generation script. Higher values lead to more varied data.
3.  **Generate Data**: Click "🚀 Generate Data". The LLM will generate a Python script, execute it, and populate the preview.
4.  **Preview & Refine**:
    *   Select a table from the dropdown to preview its generated data.
    *   To refine the data generation logic, enter instructions in the "Refinement instructions" text box (e.g., "add a new column named `is_active` to the users table", "ensure all user emails are from 'example.com'").
    *   Click "Submit Refinement" to regenerate the script and data based on your feedback.
5.  **Persistence**: Click "💾 Save to PostgreSQL" to save all generated DataFrames to your connected PostgreSQL database. This will wipe and recreate the `public` schema.

### Tab 2: Talk to your Data

1.  **Ensure Data is Persisted**: Make sure you have generated and saved data to PostgreSQL from the "Data Generation" tab.
2.  **Ask Questions**: Type your natural language questions about your data into the chat input box (e.g., "How many users were created last week?", "Show me the average order value by customer", "Plot the number of books published per author as a bar chart").
3.  **View Results**: The LLM will generate and execute a SQL query. The results will be displayed as a DataFrame, and if suitable, a chart will also be rendered.
4.  **Inspect SQL**: The generated SQL query will be displayed for transparency and debugging.

## Technologies Used

*   **Python**: Programming language
*   **Streamlit**: Web application framework
*   **Google Gemini API**: Large Language Model for AI capabilities
*   **pandas**: Data manipulation and analysis
*   **Faker**: Synthetic data generation
*   **SQLAlchemy**: ORM and database toolkit
*   **psycopg2-binary**: PostgreSQL adapter for Python
*   **python-dotenv**: Loading environment variables
*   **pydantic-settings**: Managing application settings
*   **LangFuse**: LLM observability and tracing
*   **seaborn**: Statistical data visualization
*   **matplotlib**: Plotting library
*   **PostgreSQL**: Relational database
*   **Docker**: Containerization
*   **uv**: Fast Python package installer and resolver

# Use a slim Python image
FROM python:3.12-bookworm

# Set the working directory
WORKDIR /app

# Install uv
RUN pip install uv

# Copy dependency files and install dependencies
COPY pyproject.toml uv.lock* ./
RUN uv pip install --system -r pyproject.toml

# Copy the rest of the application code
COPY . .

# Expose the Streamlit port and run the application
EXPOSE 8501
CMD ["streamlit", "run", "app.py"]

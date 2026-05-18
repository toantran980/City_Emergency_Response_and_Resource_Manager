# --- Stage 1: Builder ---
FROM python:3.11-slim as builder

WORKDIR /app

# Install heavy system compilers needed to build C-extensions
RUN apt-get update && apt-get install -y \
    build-essential \
    libspatialindex-dev \
    && rm -rf /var/lib/apt/lists/*

# Install 'uv' (The blazing fast Rust package manager)
RUN pip install --no-cache-dir uv

# Copy the requirements file
COPY requirements.txt .

# Create a virtual environment and use uv to install packages insanely fast!
RUN uv venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"
RUN uv pip install -r requirements.txt


# --- Stage 2: Runner (Lightweight Final Image) ---
FROM python:3.11-slim

WORKDIR /app

# Install ONLY the runtime C-library required for OSMnx/Geopandas (No heavy compilers!)
RUN apt-get update && apt-get install -y \
    libspatialindex-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy the fully compiled virtual environment from the Builder stage
COPY --from=builder /opt/venv /opt/venv

# Make sure Python uses our virtual environment
ENV PATH="/opt/venv/bin:$PATH"
ENV AUTH_ENABLED=true
ENV AUTH_ACCOUNTS_FILE=/app/data/accounts.json

# Copy the actual application files
COPY . .
RUN mkdir -p /app/data

# Expose Streamlit port
EXPOSE 8501

# Run the application
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]

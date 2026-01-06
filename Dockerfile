# Use a slim Python base image
FROM python:3.12-slim

# Set working directory
WORKDIR /app

# Install uv (fast Python package/dependency manager)
RUN pip install --no-cache-dir uv

# Copy dependency file first (better caching)
COPY pyproject.toml uv.lock ./

# Install dependencies with uv
RUN uv sync --frozen --no-dev

# Copy the rest of your app
COPY . .

# Expose Streamlit’s default port
EXPOSE 8501

# Set environment variables for Streamlit
ENV STREAMLIT_SERVER_HEADLESS=true \
    STREAMLIT_SERVER_PORT=8501 \
    STREAMLIT_SERVER_ENABLECORS=false \
    STREAMLIT_SERVER_ENABLEXsrfProtection=false

# Run Streamlit app via uv (replace `app.py` with your script name)
CMD ["uv", "run", "streamlit", "run", "webapp_council.py"]

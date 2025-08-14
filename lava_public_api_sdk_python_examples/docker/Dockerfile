FROM python:3.10-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY test_server.py .
COPY examples/ ./examples/

# Copy SDK from parent directory (in real deployment, this would be installed via pip)
COPY ../lava_public_api_sdk_python/src ./lava_sdk/

# Expose ports
EXPOSE 8888 8080

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
  CMD curl -f http://localhost:8888/health || exit 1

# Default command - start test server
CMD ["python", "test_server.py", "--host", "0.0.0.0", "--port", "8888"]

FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies including curl for healthcheck
RUN apt-get update && apt-get install -y \
    gcc \
    sqlite3 \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better Docker layer caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY docker_app.py .

# Create data directory for SQLite database
RUN mkdir -p /app/data

# Expose port 5000 (Docker app runs on 5000 in container)
EXPOSE 5000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:5000/health || exit 1

# Set environment variables with defaults
ENV INKBIRD_IP=192.168.1.170
ENV DEVICE_ID=ebe68bf20a45e83945l5q6
ENV LOCAL_KEY=MiPEx}<M:Zj@8<X!
ENV PROTOCOL_VERSION=3.4
ENV DATA_LOG_INTERVAL=60
ENV DATABASE_PATH=/app/data/inkbird.db
ENV SECRET_KEY=inkbird-secret-key
ENV PYTHONUNBUFFERED=1

# Create non-root user
RUN useradd -m -u 1000 inkbird && chown -R inkbird:inkbird /app
USER inkbird

# Start the application
CMD ["python", "docker_app.py"]
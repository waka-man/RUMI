# Backend Dockerfile for RUMI Flask Application
FROM python:3.12-slim

# Set working directory
WORKDIR /app

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Install system dependencies
# Use HTTPS mirrors and install ca-certificates first so apt can work when HTTP (port 80) is blocked
RUN set -eux; \
    rm -f /etc/apt/sources.list.d/debian.sources || true; \
    printf '%s\n' \
        'deb https://deb.debian.org/debian trixie main' \
        'deb https://deb.debian.org/debian trixie-updates main' \
        'deb https://security.debian.org/debian-security trixie-security main' \
    > /etc/apt/sources.list; \
    apt-get update -y; \
    apt-get install -y --no-install-recommends ca-certificates apt-transport-https gnupg1 dirmngr || true; \
    apt-get update -y; \
    apt-get install -y --no-install-recommends \
        postgresql-client \
        gcc \
        python3-dev \
        libpq-dev; \
    rm -rf /var/lib/apt/lists/*

# Copy requirements file
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create non-root user for security
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

# Expose port
EXPOSE 5000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:5000/api/auth/login').read()" || exit 1

# Run the application
CMD ["python", "run.py"]

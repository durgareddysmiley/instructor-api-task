############################
# Stage 1: Builder
############################
FROM python:3.11-slim AS builder

# Set working directory
WORKDIR /app

# Copy and install Python deps
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt


############################
# Stage 2: Runtime
############################
FROM python:3.11-slim AS runtime

# Set timezone to UTC
ENV TZ=UTC

# Install cron + tzdata + bash and small utilities
RUN apt-get update && \
    DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
      cron tzdata bash procps curl && \
    ln -sf /usr/share/zoneinfo/UTC /etc/localtime && \
    dpkg-reconfigure -f noninteractive tzdata && \
    apt-get clean && rm -rf /var/lib/apt/lists/*

# Working directory
WORKDIR /app

# Copy Python libs from builder
COPY --from=builder /usr/local/lib/python3.11 /usr/local/lib/python3.11

# Copy app source files
COPY api_server.py .
COPY decrypt_seed.py .
COPY totp_generation.py .
COPY generate_keys.py .
COPY encrypted_seed.txt .
COPY student_private.pem .
COPY student_public.pem .
COPY instructor_public.pem .
COPY data ./data
COPY scripts ./scripts

# Ensure cron.d exists then copy cron file into it
RUN mkdir -p /etc/cron.d
COPY cron/2fa-cron /etc/cron.d/2fa-cron

# Ensure proper permissions and register the cron file
RUN chmod 0644 /etc/cron.d/2fa-cron && \
    crontab /etc/cron.d/2fa-cron || true

# Create runtime mount points (for Docker volumes)
RUN mkdir -p /data /cron
VOLUME ["/data", "/cron"]

# Expose API port
EXPOSE 8080

# Start cron and the API server.
# Use a small wrapper that runs cron in foreground then starts uvicorn.
# We ensure cron starts first; use exec to prevent shell children issues.
CMD ["bash", "-c", "cron -f & python3 api_server.py"]



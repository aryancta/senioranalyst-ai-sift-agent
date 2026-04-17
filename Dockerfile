# Multi-stage Dockerfile for SeniorAnalyst-AI
FROM node:20-alpine AS frontend-builder

# Install dependencies
WORKDIR /app/frontend
COPY frontend/package*.json ./
RUN npm ci --only=production

# Copy source and build
COPY frontend/ ./
RUN npm run build

# Production stage
FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    supervisor \
    && rm -rf /var/lib/apt/lists/*

# Install Node.js for serving frontend
RUN curl -fsSL https://deb.nodesource.com/setup_20.x | bash - \
    && apt-get install -y nodejs

# Create app directory
WORKDIR /app

# Copy backend code
COPY backend/ ./backend/
COPY cli/ ./cli/

# Install Python dependencies
RUN pip install --no-cache-dir -r backend/requirements.txt

# Copy built frontend
COPY --from=frontend-builder /app/frontend/.next ./frontend/.next
COPY --from=frontend-builder /app/frontend/public ./frontend/public
COPY --from=frontend-builder /app/frontend/package*.json ./frontend/
COPY frontend/next.config.mjs ./frontend/
RUN cd frontend && npm ci --only=production

# Copy startup scripts
COPY docker/ ./docker/

# Create directories
RUN mkdir -p /app/data /app/outputs /app/logs

# Environment variables
ENV PYTHONPATH=/app/backend
ENV DATABASE_URL=sqlite:////app/data/senioranalyst.db
ENV OUTPUT_DIR=/app/outputs
ENV CASE_DATA_DIR=/app/data/cases
ENV USE_MOCK_MCP=true

# Expose port
EXPOSE 3000

# Copy supervisor configuration
COPY <<EOF /etc/supervisor/conf.d/supervisord.conf
[supervisord]
nodaemon=true
user=root
logfile=/app/logs/supervisord.log
pidfile=/app/logs/supervisord.pid

[program:backend]
command=uvicorn app.main:app --host 0.0.0.0 --port 8000
directory=/app/backend
autostart=true
autorestart=true
stderr_logfile=/app/logs/backend.err.log
stdout_logfile=/app/logs/backend.out.log
environment=PYTHONPATH="/app/backend"

[program:frontend]
command=npm start
directory=/app/frontend
autostart=true
autorestart=true
stderr_logfile=/app/logs/frontend.err.log
stdout_logfile=/app/logs/frontend.out.log

[program:init]
command=python scripts/init_db.py
directory=/app/backend
autostart=true
autorestart=false
startsecs=0
exitcodes=0
stderr_logfile=/app/logs/init.err.log
stdout_logfile=/app/logs/init.out.log
priority=100
EOF

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD curl -f http://localhost:3000/api/health || exit 1

# Start supervisor
CMD ["/usr/bin/supervisord", "-c", "/etc/supervisor/conf.d/supervisord.conf"]
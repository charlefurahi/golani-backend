# ── Stage: Python dependencies ─────────────────────────────────
FROM python:3.12-slim

WORKDIR /app

# System libs for Pillow + psycopg2
RUN apt-get update && apt-get install -y \
    gcc \
    libpq-dev \
    libjpeg-dev \
    zlib1g-dev \
    && rm -rf /var/lib/apt/lists/*

# Install Python packages (cached layer)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy project source
COPY . .

# Create required directories
RUN mkdir -p /app/media /app/staticfiles

# Collect static files using a dummy SECRET_KEY (no DB needed for this step)
# Real SECRET_KEY is injected at runtime via environment variable
RUN SECRET_KEY="build-time-placeholder-not-used-in-production" \
    DATABASE_URL="sqlite:////tmp/build.db" \
    DEBUG="False" \
    ALLOWED_HOSTS="*" \
    python manage.py collectstatic --noinput

EXPOSE 8000

# Runtime entrypoint: migrate then start gunicorn
CMD ["sh", "-c", \
  "python manage.py migrate --noinput && \
   gunicorn golanisda_backend.wsgi:application \
     --bind 0.0.0.0:8000 \
     --workers 3 \
     --worker-class sync \
     --timeout 120 \
     --access-logfile - \
     --error-logfile -"]

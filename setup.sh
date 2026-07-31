#!/bin/bash
# GolaniSDA Backend Setup Script
# Run this script to set up and start the backend

echo "=== GolaniSDA Backend Setup ==="

# Navigate to project directory
cd "$(dirname "$0")"

# Create virtual environment if not exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate venv
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt --quiet

# Copy .env if not exists
if [ ! -f ".env" ]; then
    echo "Creating .env file..."
    cat > .env << 'EOF'
SECRET_KEY=django-insecure-golanisda-dev-secret-key-change-in-production-2024
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1,0.0.0.0
DATABASE_URL=sqlite:///db.sqlite3
CORS_ALLOWED_ORIGINS=http://localhost:5173,http://localhost:3000,http://localhost:4173,http://127.0.0.1:5173,http://127.0.0.1:3000
MEDIA_URL=/media/
MEDIA_ROOT=media
FRONTEND_URL=http://localhost:5173
JWT_ACCESS_TOKEN_LIFETIME_MINUTES=60
JWT_REFRESH_TOKEN_LIFETIME_DAYS=7
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
DEFAULT_FROM_EMAIL=noreply@golanisda.church
EOF
fi

# Run migrations
echo "Running migrations..."
python manage.py migrate --run-syncdb

# Create superuser if requested
if [ "$1" = "--create-admin" ]; then
    echo "Creating admin user..."
    echo "Enter admin details:"
    python manage.py createsuperuser
fi

# Collect static files
python manage.py collectstatic --noinput --quiet 2>/dev/null || true

echo ""
echo "=== Starting backend server ==="
echo "API will be available at: http://127.0.0.1:8000/api/v1/"
echo "Admin panel at:           http://127.0.0.1:8000/admin/"
echo "API docs at:              http://127.0.0.1:8000/api/docs/"
echo ""
python manage.py runserver 0.0.0.0:8000

# GolaniSDA Backend

Django REST Framework backend for the GolaniSDA Church website.

## Quick Start

```bash
git clone <repo>
cd golanisda_backend
chmod +x setup.sh && ./setup.sh
```

## Manual Setup

```bash
python3 -m venv venv
source venv/bin/activate       # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # Fill in your values
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## Environment Variables

Copy `.env.example` to `.env` and fill in:

| Variable | Description |
|---|---|
| `SECRET_KEY` | Django secret key |
| `DEBUG` | `True` for dev, `False` for prod |
| `ALLOWED_HOSTS` | Comma-separated list of allowed hosts |
| `DATABASE_URL` | PostgreSQL connection string |
| `CORS_ALLOWED_ORIGINS` | Frontend URL(s), e.g. `http://localhost:5173` |
| `EMAIL_HOST` | SMTP host |
| `EMAIL_HOST_USER` | SMTP username |
| `EMAIL_HOST_PASSWORD` | SMTP password |
| `CLOUDINARY_URL` | Cloudinary URL for media uploads |

## API Endpoints

| Endpoint | Description |
|---|---|
| `GET /api/v1/sermons/` | List sermons |
| `GET /api/v1/events/` | List events |
| `GET /api/v1/announcements/` | List announcements |
| `GET /api/v1/gallery/albums/` | Gallery albums |
| `GET /api/v1/donations/campaigns/` | Donation campaigns |
| `POST /api/v1/contact/` | Send contact message |
| `POST /api/v1/contact/newsletter/subscribe/` | Newsletter signup |
| `GET /api/v1/leadership/` | Church leaders |
| `POST /api/v1/auth/login/` | JWT login |
| `GET /api/docs/` | Swagger UI |

## Deployment

### Heroku / Railway
```bash
git push heroku main
heroku run python manage.py migrate
```

### Manual
Set `DEBUG=False`, configure PostgreSQL, run with `gunicorn golanisda_backend.wsgi`.

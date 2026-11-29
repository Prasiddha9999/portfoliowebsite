# Portfolio Website

Personal portfolio site of Prasiddha Regmi, built with Django. Content (projects, experience, skills, posts) is managed from the Django admin, and the site includes a Gemini-powered chat assistant and a weather widget.

Live: https://regmicode.com

## Requirements

- Python 3.11 (the server runs 3.11, and 3.12 also works)
- No database server: local development uses SQLite

## Local setup

The settings package is `Portfolio/` with a capital P. On macOS the filesystem is case-insensitive, so a checkout that ever had a lowercase `portfolio/` folder can break imports. Clone into a fresh folder.

1. Clone and enter the repo:
   ```bash
   git clone https://github.com/Prasiddha9999/portfoliowebsite.git
   cd portfoliowebsite
   ```
2. Create a virtual environment and install dependencies:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```
3. Create your `.env` and fill it in:
   ```bash
   cp .env.example .env
   ```
   Generate a value for `SECRETS_ENCRYPTION_KEY` with:
   ```bash
   python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
   ```
   Set `DJANGO_DEBUG=1` for local development.
4. Create the database and an admin user:
   ```bash
   python manage.py migrate
   python manage.py createsuperuser
   ```
5. Optional: load sample content:
   ```bash
   python manage.py populate_dynamic_data
   python manage.py populate_data
   python manage.py populate_interests
   ```
6. Run the server:
   ```bash
   python manage.py runserver
   ```
   Open http://127.0.0.1:8000 and the admin at http://127.0.0.1:8000/admin/.

### API keys

The chat assistant needs `GOOGLE_API_KEY` and the weather widget needs `OPENWEATHER_API_KEY`. Add them in Admin → Site secrets → API secrets, where they are stored encrypted with `SECRETS_ENCRYPTION_KEY`. If a key is not stored there, the code falls back to the environment variable of the same name. The site runs without them, and only those two features stop working.

## Environment variables

| Name | Required | Purpose |
|---|---|---|
| `DJANGO_SECRET_KEY` | Required | Django secret key. Startup fails without it. |
| `DJANGO_DEBUG` | Optional | `1` turns on debug mode. Any other value, or unset, means off. |
| `SECRETS_ENCRYPTION_KEY` | Required to use API secrets | Fernet key that encrypts and decrypts the API secrets stored in the admin. |
| `GOOGLE_API_KEY` | Optional | Fallback Gemini key for the chat assistant when none is stored in the admin. |
| `GEMINI_API_KEY` | Optional | Alternative name for the Gemini key, checked after `GOOGLE_API_KEY`. |
| `OPENWEATHER_API_KEY` | Optional | Fallback OpenWeatherMap key for the weather widget. |
| `DEBUG` | Optional | `true` prints a traceback if the agent-data update at startup fails. |

## Deploy

Open a PR into `main`. To release, merge `main` → `production` with a merge commit. GitHub Actions deploys to the cPanel server automatically. Secrets live only in the server's `.env` and are never committed.

## Contributing

Fork the repo, create a branch, and open a PR into `main`. Only the owner merges.

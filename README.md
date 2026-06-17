# ✈️ AeroX — Airport Management System

**AeroX** is a full-featured airport activity management, flight booking, and tracking system built with Python and Flask.

## Features

- **Flight Booking** — Search, view, and book flights (Economy / Business / First Class)
- **Google OAuth Login** — Sign in with your Google account (with demo mode for testing)
- **Airport Activity Tracking** — Full audit trail of all operations
- **Admin Dashboard** — Manage airplanes, schedule flights, view revenue & activity logs
- **REST API** — JSON endpoints for flights, bookings, and stats
- **CLI Interface** — Terminal-based management (legacy)
- **Comprehensive Error Handling** — Custom exception hierarchy with user-friendly messages

## Quick Start

### Install

```bash
pip install -e .
```

### Run the Web App

```bash
# Start the server (demo mode — no Google credentials needed)
aerox-web
# or
python -m aerox.app

# Open http://localhost:5000 in your browser
# Click "Sign In" → Demo login (auto-creates admin user)
```

### Google OAuth Setup (Optional)

To enable real Google login:

1. Go to [Google Cloud Console](https://console.cloud.google.com/apis/credentials)
2. Create an OAuth 2.0 Client ID (Web Application)
3. Set authorized redirect URI to `http://localhost:5000/auth/login/callback`
4. Export the credentials:

```bash
export GOOGLE_CLIENT_ID="your-client-id"
export GOOGLE_CLIENT_SECRET="your-client-secret"
aerox-web
```

### Run the CLI

```bash
aerox
# or
python -m aerox
```

### Run Tests

```bash
pip install -e ".[dev]"
python -m pytest tests/ --cov=aerox --cov-report=term-missing -v
```

## Project Structure

```
aerox/
├── app.py                    # Flask app factory & entry point
├── web/
│   ├── config.py             # Configuration
│   ├── database.py           # SQLAlchemy models (User, Airplane, Flight, Booking, ActivityLog)
│   ├── auth.py               # Google OAuth & demo login
│   ├── routes.py             # Web routes & API endpoints
│   ├── errors.py             # Error handlers (400-500)
│   ├── templates/            # Jinja2 HTML templates
│   └── static/               # CSS, JS assets
├── models/                   # Core domain models
├── services/                 # Business logic services
├── cli/                      # Terminal CLI interface
├── utils/                    # Validators & formatters
└── exceptions.py             # Custom exception hierarchy
```

## API Endpoints

| Endpoint | Method | Auth | Description |
|---|---|---|---|
| `/api/flights` | GET | No | List upcoming flights |
| `/api/flights/<id>` | GET | No | Flight details |
| `/api/bookings` | GET | Yes | User's bookings |
| `/api/stats` | GET | Admin | System statistics |

## Tech Stack

- **Backend**: Flask, SQLAlchemy, Flask-Login
- **Auth**: Google OAuth 2.0 via Authlib
- **Database**: SQLite (default, configurable)
- **Frontend**: Bootstrap 5, Bootstrap Icons
- **Testing**: pytest, pytest-cov
- **Linting**: Ruff

## License

See [LICENSE](LICENSE).

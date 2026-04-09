# Smart Chatbot - Fullstack Mini Project

A complete **authentication + chatbot** fullstack application with:
- **Login System** - Email/password authentication with JWT tokens
- **Chatbot Dashboard** - Real-time chat interface with streaming responses
- **REST API** - FastAPI backend with secure endpoints
- **Session Persistence** - localStorage-based token management

## Quick Start

### 1️⃣ Setup Test Users
```powershell
python setup_test_users.py
```

This creates two test users:
- **Admin**: `admin@test.com` / `admin123`
- **User**: `user@test.com` / `user123`

### 2️⃣ Install Dependencies
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 3️⃣ Start Backend Server
```powershell
python -m uvicorn app.main:app --reload --port 8000
```

### 4️⃣ Open Login Page
```
file:///c:/Users/User/Desktop/Demolive/ui/login.html
```

## Features

### Frontend
- **login.html** - login form with backend URL configuration
- **chatbot.html** - Full-featured chatbot dashboard
  - View conversation history
  - Real-time message streaming
  - JWT token auto-loading from localStorage
  - Logout functionality

### Backend
- **FastAPI** - Modern async Python web framework
- **JWT Authentication** - Secure token-based auth
- **CORS Enabled** - Frontend can call backend from any origin
- **Streaming Responses** - SSE-based real-time chat streaming

## Architecture

```
Frontend (HTML/JS)
    ↓
login.html → /auth/login → JWT Token → localStorage
    ↓
chatbot.html (Protected Routes)
    ├─ /chatbot/history (list conversations)
    ├─ /chatbot/messages (get messages)
    ├─ /chatbot/stream (send message + stream response)
    └─ All routes require Bearer token
```

## Configuration

### Environment Variables (.env)

Key settings:
- `JWT_SECRET` - Secret key for signing JWT tokens
- `FRONTEND_URL` - Base URL for redirects (default: http://localhost:3000)
- `CHATBOT_TIMEOUT` - Response timeout in seconds (if implemented)

All other settings (SMTP, Elasticsearch, Redis) are **optional** for this mini project.

## Testing

See [TESTING.md](TESTING.md) for complete testing guide including:
- Test scenarios (valid/invalid login, logout, etc.)
- Debugging tips
- Network troubleshooting

## File Structure

```
Demolive/
├── ui/
│   ├── login.html              ← Login page
│   ├── chatbot.html            ← Chatbot dashboard (protected)
│   └── chatbot_dashboard.py    ← HTML template generator
├── app/
│   ├── main.py                 ← FastAPI app + routers
│   └── api/
│       ├── routes/
│       │   ├── auth.py         ← /auth endpoints
│       │   └── chatbot.py      ← /chatbot endpoints
│       └── schema/             ← Pydantic models
├── utils/
│   ├── auth.py                 ← JWT & password utilities
│   ├── user_store.py           ← User lookup functions
│   └── rate_limiter.py         ← Rate limiting
├── config/
│   └── config.py               ← App configuration
├── data/
│   └── users.json              ← User store (test users)
├── setup_test_users.py         ← Create test users
├── TESTING.md                  ← Testing guide
└── README.md                   ← This file
```

## Available Endpoints

### Authentication (`/auth`)
- `POST /auth/login` - Login with email/password
- `GET /auth/me` - Get current user info
- `POST /auth/logout` - Logout (stateless)

### Chatbot (`/chatbot`)*
- `GET /chatbot/history` - List conversations
- `GET /chatbot/messages` - Get messages in conversation
- `POST /chatbot/stream` - Send message + stream response
- `POST /chatbot/new` - Create new conversation
- `PATCH /chatbot/title` - Update conversation title
- `DELETE /chatbot` - Delete conversation
- `POST /chatbot/end` - End conversation

*Requires authentication (Bearer token in header)

## Health Check

```bash
curl http://localhost:8000/health
# Response: {"status": "healthy", "service": "diwan-backend"}
```

## API Documentation

After starting the backend, visit:
```
http://localhost:8000/docs
```

This opens Swagger UI with interactive endpoint testing.
SMTP_HOST
SMTP_PORT
SMTP_USER
SMTP_PASSWORD
SMTP_FROM
SMTP_USE_TLS
APP_LOGIN_URL
APP_ACTIVATE_URL
APP_RESET_URL
SUPPORT_EMAIL

## Dev vs Prod

**Dev (local)**
- You run Redis, Whisper, Celery, and the API as separate local processes.
- Endpoints are usually `localhost` in `settings.yaml` or environment variables.

**Prod (single-instance deployment)**
- Redis, Whisper, Elasticsearch, and LLM are provided as internal endpoints by infrastructure.
- You only change endpoint values in `settings.yaml` or env vars (no code changes).

Example:

```env
# Dev
CELERY_BROKER_URL=redis://localhost:6379/0

# Prod
CELERY_BROKER_URL=redis://10.x.x.x:6379/0
```

**Note for multi-replica scaling**
- If you run multiple API/worker replicas, you will need shared state (registry DB) and external workers.
- Current implementation assumes a single instance for source lifecycle management.

## Run Whisper Server

Required for live transcription.

```powershell
.\.venv\Scripts\Activate.ps1
faster-whisper-server large-v3 --host 0.0.0.0 --port 8000
```

Whisper endpoint expected by this backend:
- `http://localhost:8000/v1/audio/transcriptions`



Health:
- `GET http://localhost:8001/health`

Docs:
- `http://localhost:8001/docs`

## Optional Celery Mode

Only needed if `USE_CELERY_FOR_SOURCES=true`.

1) Start Redis

```powershell
docker run --name diwan-redis -p 6379:6379 -d redis:7
```

2) Start worker

```powershell
.\.venv\Scripts\Activate.ps1
$env:USE_CELERY_FOR_SOURCES="true"
$env:CELERY_BROKER_URL="redis://localhost:6379/0"
$env:CELERY_RESULT_BACKEND="redis://localhost:6379/1"
celery -A services.transcription_service.worker.celery_app:celery_app worker --pool=threads --concurrency=100
```

## Run API

```powershell
.\.venv\Scripts\Activate.ps1
uvicorn app.main:app --port 8001 --reload
```

## Main API Endpoints

### Accounts & Auth
- `POST /organizations` (admin)
- `POST /accounts/owners` (admin)
- `POST /accounts/members` (owner)
- `POST /accounts/activate`
- `POST /accounts/resend-invite`
- `POST /accounts/resend-invite-link`
- `POST /auth/login`
- `POST /auth/forgot-password`
- `POST /auth/reset-password`

### Sources
- `GET /sources`
- `GET /sources/{source_id}`
- `POST /sources`
- `PUT /sources/{source_id}`
- `DELETE /sources/{source_id}`
- `POST /sources/{source_id}/start`
- `POST /sources/{source_id}/stop`

### Alerts
- `GET /alerts`
- `GET /alerts/{alert_id}`
- `POST /alerts`
- `PUT /alerts/{alert_id}`
- `DELETE /alerts/{alert_id}`

### Search
- `GET /search`

### Summarizer
- `GET /summarizer/dashboard`
- `POST /summarizer`
- `POST /summarizer/stream`

## Stream Testing (CMD)

```bat
curl -i -N -X POST "http://127.0.0.1:8001/summarizer/stream" -H "Content-Type: application/json" -d "{\"source_name\":\"diwanfm\",\"start\":\"2026-02-11T00:00:00Z\",\"end\":\"2026-02-13T00:00:00Z\",\"interval_minutes\":60,\"language\":\"ar\"}"
```

## Troubleshooting

### `POST /summarizer/stream` returns `503`
Usually LLM endpoint is unreachable or misconfigured.
- Check `config/settings.yaml` -> `llm.path`
- Test endpoint manually:

```powershell
Invoke-RestMethod -Method Post -Uri "http://localhost:11434/api/generate" -ContentType "application/json" -Body '{"model":"gpt-oss:120b","prompt":"OK","stream":false}'
```

### `POST /summarizer/stream` returns `404` with "No transcription data"
The selected date range has no indexed transcriptions.
- Expand `start/end` or increase `days_back`
- Verify data exists in `transcriptions_<source>` index

### Stream starts but no visible output
- Confirm API path is exactly `/summarizer/stream`
- Confirm LLM endpoint works
- Confirm date range overlaps indexed timestamps

## Notes

- Summarizer stream now performs preflight checks before opening stream.
- Preflight prevents silent `200 OK` empty stream when dependencies are down.

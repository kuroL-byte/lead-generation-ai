# Real Estate Lead Conversion System v1

Production-ready MVP backend for converting real estate leads into qualified prospects and booked site visits with AI qualification, WhatsApp automation, agent assignment, follow-ups, and analytics.

## Architecture

- FastAPI REST API under `/api`
- PostgreSQL with SQLAlchemy 2.0 models and Alembic migrations
- Redis + RQ worker for background jobs
- JWT authentication with role-based dependency support
- AI provider abstraction for OpenAI, Claude, and local mock qualification
- WhatsApp provider abstraction for Meta WhatsApp Business API and local mock sending
- Google Calendar adapter with local mock event IDs
- Pytest integration tests using SQLite and inline job execution

## Main Modules

- Auth: registration, login, JWT access tokens, password hashing, roles
- Leads: CRUD, pagination, search, filters, CSV import
- AI: strict JSON qualification result, fallback scoring, audit log update
- WhatsApp: send text/template messages, verify webhook, receive webhook, store messages
- Agents: CRUD, active-agent round-robin assignment, manual override, assignment history
- Site Visits: booking, status updates, mock calendar event creation
- Follow-ups: scheduled reminders, send-now endpoint, worker processor
- Projects: CRUD
- Analytics: overview, source performance, agent performance, funnel, site visits

## Environment

Copy `.env.example` to `.env` and set production values before deployment.

```bash
cp .env.example .env
```

Important variables:

- `DATABASE_URL`: PostgreSQL SQLAlchemy URL, for example `postgresql+psycopg://postgres:postgres@postgres:5432/real_estate_leads`
- `REDIS_URL`: Redis URL for RQ
- `JWT_SECRET_KEY`: strong secret for signing access tokens
- `AI_PROVIDER`: `mock`, `openai`, or `claude`
- `OPENAI_API_KEY` / `ANTHROPIC_API_KEY`: optional real AI provider credentials
- `WHATSAPP_ACCESS_TOKEN`, `WHATSAPP_PHONE_NUMBER_ID`, `WHATSAPP_VERIFY_TOKEN`: Meta WhatsApp settings
- `GOOGLE_CALENDAR_CREDENTIALS_JSON`: future real calendar credentials hook
- `APP_ENV`: `local`, `test`, or deployment environment name
- `CORS_ORIGINS`: comma-separated allowed origins

When credentials are missing, the system uses safe mock adapters for AI, WhatsApp, and calendar.

## Run With Docker

```bash
docker compose up --build
```

Services:

- `api`: FastAPI app on `http://localhost:8000`
- `postgres`: PostgreSQL 16
- `redis`: Redis 7
- `worker`: RQ worker processing the default queue

The API and worker run `alembic upgrade head` on startup.

## Run Locally

Install dependencies:

```bash
python -m pip install -e ".[dev]"
```

Run migrations:

```bash
alembic upgrade head
```

Start the API:

```bash
uvicorn app.main:app --reload
```

Start the worker:

```bash
python -m app.worker
```

Open API docs:

- Swagger UI: `http://localhost:8000/docs`
- OpenAPI JSON: `http://localhost:8000/openapi.json`

## API Map

Auth:

- `POST /api/auth/register`
- `POST /api/auth/login`

Leads:

- `POST /api/leads`
- `GET /api/leads`
- `GET /api/leads/{id}`
- `PATCH /api/leads/{id}`
- `DELETE /api/leads/{id}`
- `POST /api/leads/import-csv`
- `POST /api/leads/{id}/assign`

AI:

- `POST /api/ai/qualify-lead`

WhatsApp:

- `GET /api/webhooks/whatsapp`
- `POST /api/webhooks/whatsapp`
- `POST /api/messages/send-whatsapp`

Agents:

- `POST /api/agents`
- `GET /api/agents`
- `PATCH /api/agents/{id}`

Projects:

- `POST /api/projects`
- `GET /api/projects`
- `GET /api/projects/{id}`
- `PATCH /api/projects/{id}`
- `DELETE /api/projects/{id}`

Site Visits:

- `POST /api/site-visits`
- `GET /api/site-visits`
- `PATCH /api/site-visits/{id}`
- `POST /api/site-visits/{id}/complete`
- `POST /api/site-visits/{id}/cancel`

Follow-ups:

- `GET /api/follow-ups`
- `POST /api/follow-ups`
- `PATCH /api/follow-ups/{id}`
- `POST /api/follow-ups/{id}/send-now`

Analytics:

- `GET /api/analytics/overview`
- `GET /api/analytics/source-performance`
- `GET /api/analytics/agent-performance`
- `GET /api/analytics/conversion-funnel`
- `GET /api/analytics/site-visits`

## Lead Lifecycle

Creating a lead triggers `process_new_lead`, which:

1. Assigns the lead to the active agent with the lowest lead count.
2. Sends the default WhatsApp welcome message.
3. Creates Day 1, 3, 7, 15, and 30 follow-ups.
4. Runs mock or configured AI qualification.
5. Writes audit logs and notifies the assigned agent through audit tracking when a lead is HOT.

In `APP_ENV=test` or with `RUN_JOBS_INLINE=true`, jobs run inline for deterministic local testing.

## WhatsApp Setup

Set these values in `.env` for Meta WhatsApp Business API:

- `WHATSAPP_ACCESS_TOKEN`
- `WHATSAPP_PHONE_NUMBER_ID`
- `WHATSAPP_VERIFY_TOKEN`

Configure the Meta webhook callback URL:

```text
https://your-domain.example.com/api/webhooks/whatsapp
```

Use `GET /api/webhooks/whatsapp` for challenge verification. Incoming messages are matched to leads by phone number and stored in `messages`.

## AI Provider Setup

For local development, keep:

```env
AI_PROVIDER=mock
```

For OpenAI:

```env
AI_PROVIDER=openai
OPENAI_API_KEY=...
```

For Claude:

```env
AI_PROVIDER=claude
ANTHROPIC_API_KEY=...
```

If provider calls fail or credentials are missing, the system falls back to deterministic mock qualification.

## Testing

```bash
python -m pytest
```

Current tests cover:

- auth registration and login
- lead creation side effects
- mock AI qualification
- WhatsApp webhook storage and qualification update
- round-robin agent assignment
- site visit creation
- analytics overview

## Deployment Notes

- Always set a strong `JWT_SECRET_KEY`.
- Use managed PostgreSQL and Redis in production.
- Run Alembic migrations before each release.
- Keep provider credentials in a secret manager, not in source control.
- Configure HTTPS before enabling real WhatsApp webhooks.
- Add observability around RQ failures, provider API latency, and webhook delivery errors.


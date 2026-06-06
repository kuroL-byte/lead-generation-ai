from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import agents, ai, analytics, auth, follow_ups, leads, messages, projects, site_visits, webhooks
from app.core.config import settings

app = FastAPI(title="Real Estate Lead Conversion System", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api")
app.include_router(projects.router, prefix="/api")
app.include_router(agents.router, prefix="/api")
app.include_router(leads.router, prefix="/api")
app.include_router(ai.router, prefix="/api")
app.include_router(messages.router, prefix="/api")
app.include_router(webhooks.router, prefix="/api")
app.include_router(site_visits.router, prefix="/api")
app.include_router(follow_ups.router, prefix="/api")
app.include_router(analytics.router, prefix="/api")


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


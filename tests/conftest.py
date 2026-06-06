import os

os.environ["APP_ENV"] = "test"
os.environ["DATABASE_URL"] = "sqlite://"
os.environ["JWT_SECRET_KEY"] = "test-secret"
os.environ["RUN_JOBS_INLINE"] = "true"

import pytest
from fastapi.testclient import TestClient

from app.core.database import engine
from app.models.all_models import *  # noqa: F403
from app.models.base import Base
from app.main import app


@pytest.fixture(autouse=True)
def reset_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def auth_headers(client):
    payload = {
        "email": "admin@example.com",
        "name": "Admin",
        "password": "super-secret",
        "role": "ADMIN",
    }
    client.post("/api/auth/register", json=payload)
    response = client.post(
        "/api/auth/login", json={"email": payload["email"], "password": payload["password"]}
    )
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def agent(client, auth_headers):
    response = client.post(
        "/api/agents",
        headers=auth_headers,
        json={"name": "Agent One", "phone": "+911111111111", "email": "agent@example.com"},
    )
    assert response.status_code == 200, response.text
    return response.json()


@pytest.fixture
def project(client, auth_headers):
    response = client.post(
        "/api/projects",
        headers=auth_headers,
        json={
            "name": "Skyline Residency",
            "description": "Premium apartments",
            "location": "Bangalore",
            "price_range": "80 lakh - 1.4 crore",
        },
    )
    assert response.status_code == 200, response.text
    return response.json()


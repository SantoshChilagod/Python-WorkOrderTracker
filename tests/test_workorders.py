import os

# Set a test connection before importing the application.
os.environ["SQLSERVER_CONNECTION_STRING"] = (
    "DRIVER={ODBC Driver 18 for SQL Server};"
    "SERVER=localhost;"
    "DATABASE=PythonWorkOrderDB;"
    "Trusted_Connection=yes"
)

import pytest
import httpx

from fastapi.testclient import TestClient

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app import models


test_engine = create_engine(
    "sqlite://",
    connect_args={
        "check_same_thread": False
    },
    poolclass=StaticPool
)

TestingSessionLocal = sessionmaker(
    bind=test_engine,
    autoflush=False,
    autocommit=False
)


def override_get_db():

    db = TestingSessionLocal()

    try:
        yield db

    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_database():

    Base.metadata.drop_all(bind=test_engine)

    Base.metadata.create_all(bind=test_engine)

    yield


def test_health_check():

    response = client.get("/health")

    assert response.status_code == 200

    assert response.json()["status"] == "Running"


def test_create_workorder():

    response = client.post(
        "/workorders",
        json={
            "Title": "CMS Login Issue",
            "Description": "User cannot log in",
            "Priority": "High",
            "AssignedTo": "Santosh"
        }
    )

    assert response.status_code == 201

    assert response.json()["Title"] == "CMS Login Issue"


def test_get_all_workorders():

    client.post(
        "/workorders",
        json={
            "Title": "CMS Login Issue",
            "Description": "User cannot log in",
            "Priority": "High"
        }
    )

    response = client.get("/workorders")

    assert response.status_code == 200

    assert len(response.json()) == 1


def test_get_workorder_by_id():

    created = client.post(
        "/workorders",
        json={
            "Title": "CMS Login Issue",
            "Description": "User cannot log in",
            "Priority": "High"
        }
    )

    workorder_id = created.json()["WorkOrderId"]

    response = client.get(
        f"/workorders/{workorder_id}"
    )

    assert response.status_code == 200

    assert response.json()["WorkOrderId"] == workorder_id


def test_update_status():

    created = client.post(
        "/workorders",
        json={
            "Title": "CMS Login Issue",
            "Description": "User cannot log in",
            "Priority": "High"
        }
    )

    workorder_id = created.json()["WorkOrderId"]

    response = client.patch(
        f"/workorders/{workorder_id}/status",
        json={
            "Status": "In Progress"
        }
    )

    assert response.status_code == 200

    assert response.json()["Status"] == "In Progress"


def test_invalid_priority():

    response = client.post(
        "/workorders",
        json={
            "Title": "CMS Login Issue",
            "Description": "User cannot log in",
            "Priority": "Invalid"
        }
    )

    assert response.status_code == 422


def test_workorder_not_found():

    response = client.get("/workorders/999")

    assert response.status_code == 404


@pytest.mark.parametrize(
    ("provider_status", "expected_detail"),
    [
        (401, "AI summarization failed: Groq returned HTTP 401"),
        (429, "AI summarization failed: Groq returned HTTP 429"),
    ],
)
def test_summarize_reports_provider_status(monkeypatch, provider_status, expected_detail):
    async def fake_post(self, url, **kwargs):
        return httpx.Response(provider_status, request=httpx.Request("POST", url))

    monkeypatch.setattr("app.ai_service.settings.GROQ_API_KEY", "test-key")
    monkeypatch.setattr(httpx.AsyncClient, "post", fake_post)
    created = client.post(
        "/workorders",
        json={"Title": "Test order", "Description": "Test description", "Priority": "High"},
    )

    response = client.post(f"/workorders/{created.json()['WorkOrderId']}/summarize")

    assert response.status_code == 502
    assert response.json()["detail"] == expected_detail


def test_summarize_reports_timeout(monkeypatch):
    async def fake_post(self, url, **kwargs):
        raise httpx.ReadTimeout("timeout")

    monkeypatch.setattr("app.ai_service.settings.GROQ_API_KEY", "test-key")
    monkeypatch.setattr(httpx.AsyncClient, "post", fake_post)
    created = client.post(
        "/workorders",
        json={"Title": "Test order", "Description": "Test description", "Priority": "High"},
    )

    response = client.post(f"/workorders/{created.json()['WorkOrderId']}/summarize")

    assert response.status_code == 502
    assert response.json()["detail"] == "AI summarization failed: Groq request timed out"


def test_summarize_rejects_invalid_response(monkeypatch):
    async def fake_post(self, url, **kwargs):
        return httpx.Response(200, json={"choices": []}, request=httpx.Request("POST", url))

    monkeypatch.setattr("app.ai_service.settings.GROQ_API_KEY", "test-key")
    monkeypatch.setattr(httpx.AsyncClient, "post", fake_post)
    created = client.post(
        "/workorders",
        json={"Title": "Test order", "Description": "Test description", "Priority": "High"},
    )

    response = client.post(f"/workorders/{created.json()['WorkOrderId']}/summarize")

    assert response.status_code == 502
    assert response.json()["detail"] == "AI summarization failed: invalid response from Groq"
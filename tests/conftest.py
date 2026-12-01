import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
from app.core.db import Base, get_db  # noqa: E402
from app.main import app, requests_by_ip  # noqa: E402


@pytest.fixture
def client():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, expire_on_commit=False)

    def override():
        with factory() as db:
            yield db

    app.dependency_overrides[get_db] = override
    requests_by_ip.clear()
    with TestClient(app) as test_client:
        test_client.db_factory = factory
        yield test_client
    app.dependency_overrides.clear()
    engine.dispose()


@pytest.fixture
def headers(client):
    token = client.post("/api/sessions", json={"language": "en"}).json()["session_id"]
    value = {"X-Session-ID": token}
    assert (
        client.post(
            "/api/consent", headers=value, json={"accepted": True, "language": "en"}
        ).status_code
        == 200
    )
    return value

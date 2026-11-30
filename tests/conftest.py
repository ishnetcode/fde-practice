import pytest
from fastapi.testclient import TestClient
from sqlalchemy.pool import StaticPool
from sqlmodel import Session, SQLModel, create_engine

from fde_practice.database import get_session
from fde_practice.ingest_api import app as ingest_app

# Renamed on import ("as ingest_app") so it can't clash with the quotes API's `app`.


@pytest.fixture
def ingest_client():
    engine = create_engine(
        "sqlite://",
        # "sqlite://" with no file name means an IN-MEMORY database: it lives only
        # while this engine exists and disappears afterwards, like EF Core's InMemory
        # provider, but it's real SQLite, so real SQL runs.
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
        # StaticPool keeps ONE connection open and reuses it. Each new connection to
        # "sqlite://" would otherwise get its own empty database.
    )
    SQLModel.metadata.create_all(engine)
    # Create the tables in this fresh in-memory database.

    def get_test_session():
        with Session(engine) as session:
            yield session
    # A replacement provider with the same shape as get_session, but using the test engine.

    ingest_app.dependency_overrides[get_session] = get_test_session
    # Every endpoint that asks for a session now gets the in-memory one.
    # The key is the REAL get_session function (the identity lesson from Day 4).

    with TestClient(ingest_app) as client:
        yield client
    # `with TestClient(...)` runs the app's lifespan (startup and shutdown).
    # Without the `with`, lifespan doesn't run.

    ingest_app.dependency_overrides.clear()
    # Teardown, as on Day 4.
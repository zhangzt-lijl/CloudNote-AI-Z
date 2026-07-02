"""Test fixtures for CloudNote-AI."""

import pytest
from app import create_app
from app.models import db


@pytest.fixture
def app():
    """Create application instance for testing."""
    app = create_app("testing")
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    """Create test client."""
    return app.test_client()


@pytest.fixture
def auth_token(client):
    """Register a user and return an access token."""
    response = client.post(
        "/api/auth/register",
        json={"username": "testuser", "email": "test@test.com", "password": "password123"},
    )
    return response.get_json()["access_token"]


@pytest.fixture
def auth_headers(auth_token):
    """Return authorization headers for authenticated requests."""
    return {"Authorization": f"Bearer {auth_token}"}


@pytest.fixture
def sample_note(client, auth_headers):
    """Create a sample note and return it."""
    response = client.post(
        "/api/notes",
        json={
            "title": "Test Note",
            "content": "This is a test note with some content for testing purposes. It contains enough text to be meaningful.",
            "tags": ["test", "sample"],
        },
        headers=auth_headers,
    )
    return response.get_json()["note"]

import os
import sys
import shutil

os.environ["FLASK_SECRET_KEY"] = "ca2-test-only-secret-key"

import pytest

# Make the app directory available for importing app.py
APP_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "app")
)
sys.path.insert(0, APP_DIR)

import app as flask_app


@pytest.fixture
def client(tmp_path, monkeypatch):
    # Create an isolated copy of the original database for this test.
    test_db = tmp_path / "expenses_test.db"
    shutil.copy2(flask_app.DB, test_db)

    # Make the application use the temporary database.
    monkeypatch.setattr(flask_app, "DB", str(test_db))

    flask_app.app.config["TESTING"] = True

    with flask_app.app.test_client() as test_client:
        yield test_client


def login(client, username, password):
    return client.post(
        "/login",
        data={
            "username": username,
            "password": password
        },
        follow_redirects=True
    )


def test_user_cannot_access_another_users_claim(client):
    # Jane logs in
    login(client, "jdoe", "password1")

    # Claim 3 belongs to Rob, not Jane
    response = client.get("/claim/3")

    assert response.status_code == 404
    assert b"Not found" in response.data


def test_staff_cannot_access_admin_user_list(client):
    # Jane logs in as an ordinary staff member
    login(client, "jdoe", "password1")

    # Staff must not access the administrator's user list
    response = client.get("/admin/users")

    assert response.status_code == 403
    assert b"Forbidden" in response.data


def test_unauthenticated_user_cannot_access_claim(client):
    response = client.get("/claim/1")

    assert response.status_code == 302
    assert "/login" in response.location


def test_unauthenticated_user_cannot_access_admin_users(client):
    response = client.get("/admin/users")

    assert response.status_code == 302
    assert "/login" in response.location


def test_unauthenticated_user_cannot_create_claim(client):
    response = client.post(
        "/claim/new",
        data={
            "merchant": "Test Merchant",
            "amount": "25.00",
            "note": "Unauthorised test"
        }
    )

    assert response.status_code == 302
    assert "/login" in response.location
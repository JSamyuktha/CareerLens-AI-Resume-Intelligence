import pytest
from fastapi.testclient import TestClient

from backend.auth_poc import COOKIE_NAME, _sessions, _sessions_lock, app


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("CAREERLENS_AUTH_POC_ENABLED", "true")
    monkeypatch.setenv("CAREERLENS_AUTH_POC_USERNAME", "poc-user")
    monkeypatch.setenv("CAREERLENS_AUTH_POC_PASSWORD", "poc-test-password")
    with _sessions_lock:
        _sessions.clear()
    with TestClient(app, base_url="https://testserver") as test_client:
        yield test_client
    with _sessions_lock:
        _sessions.clear()


def test_login_sets_secure_http_only_cookie_and_me_accepts_it(client):
    response = client.post(
        "/login",
        json={"username": "poc-user", "password": "poc-test-password"},
    )

    assert response.status_code == 200
    assert response.json() == {"authenticated": True}
    cookie_header = response.headers["set-cookie"].lower()
    assert "httponly" in cookie_header
    assert "secure" in cookie_header
    assert "samesite=lax" in cookie_header
    assert "path=/" in cookie_header
    assert COOKIE_NAME in cookie_header
    assert "poc-test-password" not in response.text

    me_response = client.get("/me")
    assert me_response.status_code == 200
    assert me_response.json() == {"username": "poc-user"}


def test_me_rejects_missing_and_invalid_sessions(client):
    assert client.get("/me").status_code == 401

    client.cookies.set(COOKIE_NAME, "not-a-valid-session")
    assert client.get("/me").status_code == 401


def test_logout_revokes_session_and_clears_cookie(client):
    login_response = client.post(
        "/login",
        json={"username": "poc-user", "password": "poc-test-password"},
    )
    assert login_response.status_code == 200
    assert client.get("/me").status_code == 200

    logout_response = client.post("/logout")
    assert logout_response.status_code == 200
    assert logout_response.json() == {"logged_out": True}
    cookie_header = logout_response.headers["set-cookie"].lower()
    assert "httponly" in cookie_header
    assert "secure" in cookie_header
    assert "samesite=lax" in cookie_header
    assert "max-age=0" in cookie_header
    assert client.get("/me").status_code == 401


def test_login_rejects_invalid_credentials(client):
    response = client.post(
        "/login",
        json={"username": "poc-user", "password": "wrong-password"},
    )

    assert response.status_code == 401
    assert client.get("/me").status_code == 401

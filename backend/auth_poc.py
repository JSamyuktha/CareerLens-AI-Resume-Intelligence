import hashlib
import hmac
import os
import secrets
import threading
import time

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

COOKIE_NAME = "career_poc_session"
SESSION_TTL_SECONDS = 1800

_sessions: dict[str, tuple[str, float]] = {}
_sessions_lock = threading.Lock()

app = FastAPI(title="CareerLens Authentication PoC")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        os.environ.get(
            "CAREERLENS_AUTH_POC_UI_ORIGIN",
            "http://127.0.0.1:8502",
        )
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["content-type"],
)


class LoginRequest(BaseModel):
    username: str
    password: str


def _token_digest(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def _get_test_credentials() -> tuple[str, str]:
    if os.environ.get("CAREERLENS_AUTH_POC_ENABLED", "").lower() != "true":
        raise HTTPException(status_code=404, detail="Not found.")

    username = os.environ.get("CAREERLENS_AUTH_POC_USERNAME", "")
    password = os.environ.get("CAREERLENS_AUTH_POC_PASSWORD", "")
    if not username or not password:
        raise HTTPException(status_code=503, detail="PoC credentials are not configured.")
    return username, password


def _remove_expired_sessions(now: float) -> None:
    expired = [digest for digest, (_, expires_at) in _sessions.items() if expires_at <= now]
    for digest in expired:
        _sessions.pop(digest, None)


@app.post("/login")
def login(payload: LoginRequest, response: Response) -> dict[str, bool]:
    username, password = _get_test_credentials()
    valid_username = hmac.compare_digest(payload.username, username)
    valid_password = hmac.compare_digest(payload.password, password)
    if not (valid_username and valid_password):
        raise HTTPException(status_code=401, detail="Invalid credentials.")

    token = secrets.token_urlsafe(32)
    token_hash = _token_digest(token)
    now = time.time()
    with _sessions_lock:
        _remove_expired_sessions(now)
        _sessions[token_hash] = (username, now + SESSION_TTL_SECONDS)

    response.set_cookie(
        key=COOKIE_NAME,
        value=token,
        max_age=SESSION_TTL_SECONDS,
        httponly=True,
        secure=True,
        samesite="lax",
        path="/",
    )
    return {"authenticated": True}


@app.get("/me")
def me(request: Request) -> dict[str, str]:
    token = request.cookies.get(COOKIE_NAME)
    if not token:
        raise HTTPException(status_code=401, detail="Authentication required.")

    token_hash = _token_digest(token)
    now = time.time()
    with _sessions_lock:
        _remove_expired_sessions(now)
        session = _sessions.get(token_hash)
    if not session:
        raise HTTPException(status_code=401, detail="Authentication required.")

    return {"username": session[0]}


@app.post("/logout")
def logout(request: Request, response: Response) -> dict[str, bool]:
    token = request.cookies.get(COOKIE_NAME)
    if token:
        with _sessions_lock:
            _sessions.pop(_token_digest(token), None)

    response.delete_cookie(
        key=COOKIE_NAME,
        path="/",
        httponly=True,
        secure=True,
        samesite="lax",
    )
    return {"logged_out": True}

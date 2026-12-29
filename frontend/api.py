"""API client for the UI.

- API_URL set  -> talks to a separate FastAPI server over HTTP.
- API_URL unset -> runs the same FastAPI app in-process (single deployable app).
"""
import os
import sys
from pathlib import Path

import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv()
BASE = os.getenv("API_URL")  # e.g. http://localhost:8000


class ApiError(Exception):
    pass


@st.cache_resource(show_spinner="Starting demo database...")
def _embedded_client():
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))
    try:  # Streamlit Cloud: DATABASE_URL can live in app secrets
        if "DATABASE_URL" in st.secrets:
            os.environ.setdefault("DATABASE_URL", st.secrets["DATABASE_URL"])
    except Exception:
        pass
    from app.database import Base, SessionLocal, engine
    from app.main import app
    from app.seed import seed_if_empty
    from fastapi.testclient import TestClient

    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        seed_if_empty(db)
    return TestClient(app)


def call(method: str, path: str, **kw):
    try:
        if BASE:
            r = requests.request(method, f"{BASE}{path}", timeout=15, **kw)
            ok = r.ok
        else:
            r = _embedded_client().request(method, path, **kw)
            ok = r.is_success
    except requests.ConnectionError:
        raise ApiError(f"Cannot reach the API at {BASE}. Is the backend running?")
    if not ok:
        try:
            detail = r.json().get("detail", r.text)
        except ValueError:
            detail = r.text
        raise ApiError(detail if isinstance(detail, str) else "Invalid input: " + str(detail)[:300])
    return r.json()


def get(path, **params):
    return call("GET", path, params=params or None)


def post(path, body=None):
    return call("POST", path, json=body)


def patch(path, body):
    return call("PATCH", path, json=body)

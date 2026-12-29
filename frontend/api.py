import os

import requests
from dotenv import load_dotenv

load_dotenv()
BASE = os.getenv("API_URL", "http://localhost:8000")


class ApiError(Exception):
    pass


def call(method: str, path: str, **kw):
    try:
        r = requests.request(method, f"{BASE}{path}", timeout=15, **kw)
    except requests.ConnectionError:
        raise ApiError(f"Cannot reach the API at {BASE}. Is the backend running?")
    if not r.ok:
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

"""Shared pytest setup.

If the Slot Lab server is not already running on BASE_URL, start it for the test run
and stop it afterwards. So `pytest` works on its own, and also against a server you
started yourself (or one running in Docker).
"""
import os
import subprocess
import sys
import time
from pathlib import Path

import pytest
import requests

BASE_URL = os.environ.get("BASE_URL", "http://localhost:8000")
ROOT = Path(__file__).resolve().parent.parent


def _is_up() -> bool:
    try:
        return requests.get(f"{BASE_URL}/health", timeout=1).status_code == 200
    except requests.RequestException:
        return False


@pytest.fixture(scope="session", autouse=True)
def server():
    if _is_up():
        yield BASE_URL
        return
    port = BASE_URL.rsplit(":", 1)[-1]
    proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app.main:app", "--port", port],
        cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    for _ in range(50):
        if _is_up():
            break
        time.sleep(0.2)
    else:
        proc.kill()
        pytest.exit("Could not start the Slot Lab server", returncode=1)
    yield BASE_URL
    proc.terminate()
    proc.wait(timeout=10)


@pytest.fixture(scope="session")
def base_url(server):
    """Also used by pytest-playwright: page.goto("/") opens BASE_URL."""
    return server


@pytest.fixture
def token(base_url):
    """A fresh player session (balance 100.00) for every test."""
    r = requests.post(f"{base_url}/api/session", json={"playerId": "pytest"})
    assert r.status_code == 201
    return r.json()["token"]


@pytest.fixture
def auth(token):
    return {"Authorization": f"Bearer {token}"}

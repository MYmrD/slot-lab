"""Regenerates the README screenshots in docs/images/ (re-run after adding your own art).

Run:  python scripts/take_screenshots.py
Starts its own server on port 8123, so it doesn't clash with one you have running.
"""
import os
import subprocess
import sys
import time
from pathlib import Path

import requests
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "images"
PORT = 8123
BASE = f"http://localhost:{PORT}"


def wait_until_up() -> None:
    for _ in range(50):
        try:
            requests.get(f"{BASE}/health", timeout=1)
            return
        except requests.RequestException:
            time.sleep(0.2)
    raise SystemExit("Server did not start")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    env = {**os.environ, "SLOTLAB_SEEDED_BUGS": "1"}
    server = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app.main:app", "--port", str(PORT)],
        cwd=ROOT, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    try:
        wait_until_up()
        with sync_playwright() as p:
            browser = p.chromium.launch()

            # 1. Game after a forced big win (desktop)
            page = browser.new_page(viewport={"width": 1100, "height": 720})
            page.goto(f"{BASE}/?debug=1")
            page.get_by_test_id("balance").filter(has_text=".").wait_for()
            page.evaluate("window.slotLab.forceNext('SEVEN,SEVEN,SEVEN')")
            page.get_by_test_id("spin-button").click()
            page.get_by_test_id("spin-button").filter(has_text="SPIN").wait_for()
            page.get_by_test_id("debug-panel").evaluate("el => el.open = true")
            page.locator("main").screenshot(path=OUT / "game.png")

            # 2. The same game on a phone
            phone = browser.new_context(**p.devices["Pixel 7"]).new_page()
            phone.goto(f"{BASE}/")
            phone.get_by_test_id("balance").filter(has_text=".").wait_for()
            phone.screenshot(path=OUT / "game-mobile.png")

            # 3. Swagger API docs
            docs = browser.new_page(viewport={"width": 1100, "height": 800})
            docs.goto(f"{BASE}/docs")
            docs.get_by_text("Slot Lab API").first.wait_for()
            docs.screenshot(path=OUT / "api-docs.png")

            browser.close()
        print(f"Saved screenshots to {OUT}")
    finally:
        server.terminate()


if __name__ == "__main__":
    main()

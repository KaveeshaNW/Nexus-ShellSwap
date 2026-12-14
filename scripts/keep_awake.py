"""Visit the hosted ShellSwap app in a real browser so Streamlit Cloud keeps it awake.

Wakes the app if it is asleep and reloads if it shows a startup error.
Exits with code 1 if the dashboard never loads, so the GitHub Actions run shows as failed.
"""

from __future__ import annotations

import os
import sys
import time

from playwright.sync_api import Error, sync_playwright

APP_URL = os.environ.get("APP_URL", "").strip() or "https://nexus-she-cnbkpjp2p2rhosqbgbtsh9.streamlit.app/"
READY_SELECTOR = '[data-testid="stTabs"]'
ERROR_SELECTOR = '[data-testid="stException"]'
WAKE_BUTTON = "get this app back up"
TIMEOUT_S = 480
STAY_S = 20


def any_visible(page, find) -> bool:
    """True if find(frame) is visible in any frame (the app is served inside an iframe)."""
    for frame in page.frames:
        try:
            if find(frame).first.is_visible():
                return True
        except Error:
            continue  # frame was replaced while loading
    return False


def main() -> int:
    with sync_playwright() as p:
        browser = p.chromium.launch(channel=os.environ.get("BROWSER_CHANNEL") or None)
        page = browser.new_page()
        page.goto(APP_URL, wait_until="domcontentloaded", timeout=120_000)

        deadline = time.monotonic() + TIMEOUT_S
        while time.monotonic() < deadline:
            wake = page.get_by_role("button", name=WAKE_BUTTON)
            if any_visible(page, lambda f: f.locator(ERROR_SELECTOR)):
                print("App shows an error, reloading...")
                page.wait_for_timeout(15_000)
                page.reload(wait_until="domcontentloaded", timeout=120_000)
            elif any_visible(page, lambda f: f.locator(READY_SELECTOR)):
                page.wait_for_timeout(STAY_S * 1000)
                print("App is awake and the dashboard loaded.")
                browser.close()
                return 0
            elif wake.count() and wake.first.is_visible():
                print("App is asleep, waking it...")
                wake.first.click()
                page.wait_for_timeout(10_000)
            page.wait_for_timeout(3_000)

        print("Dashboard did not load in time.", file=sys.stderr)
        browser.close()
        return 1


if __name__ == "__main__":
    sys.exit(main())

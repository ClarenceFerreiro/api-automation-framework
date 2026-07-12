#!/usr/bin/env python3
"""Run pytest and send a summary to Telegram.

Usage:
    PYTHONPATH=src python send_report.py

Reads TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID from .env or environment.
Falls back to the same credentials as the telegram-allert-bot.
"""

from __future__ import annotations

import os
import subprocess
import sys
import xml.etree.ElementTree as ET

import requests
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "405995403")
BASE_URL = os.getenv("BASE_URL", "https://dummyjson.com")


def run_tests() -> tuple[int, str]:
    """Run pytest, return (exit_code, junit_xml_path)."""
    junit_path = os.path.join("reports", "results.xml")
    html_path = os.path.join("reports", "report.html")
    os.makedirs("reports", exist_ok=True)

    cmd = [
        sys.executable, "-m", "pytest", "tests/",
        "--html=" + html_path,
        "--self-contained-html",
        "--junitxml=" + junit_path,
        "-v", "--tb=short",
    ]

    env = os.environ.copy()
    env["PYTHONPATH"] = "src"

    result = subprocess.run(cmd, env=env, capture_output=True, text=True)
    return result.returncode, junit_path


def parse_junit(xml_path: str) -> dict:
    """Parse JUnit XML, return test stats."""
    tree = ET.parse(xml_path)
    root = tree.getroot()
    # JUnit XML root is <testsuites>, stats are on child <testsuite>
    suite = root if root.tag == "testsuite" else root.find("testsuite")
    if suite is None:
        suite = root
    tests = int(suite.attrib.get("tests", 0))
    failures = int(suite.attrib.get("failures", 0))
    errors = int(suite.attrib.get("errors", 0))
    skipped = int(suite.attrib.get("skipped", 0))
    passed = tests - failures - errors - skipped
    time = suite.attrib.get("time", "?")
    return {
        "total": tests,
        "passed": passed,
        "failed": failures,
        "errors": errors,
        "skipped": skipped,
        "time": time,
    }


def send_telegram(stats: dict, exit_code: int) -> None:
    """Send test summary to Telegram."""
    if not BOT_TOKEN:
        print("⚠️  TELEGRAM_BOT_TOKEN not set — skipping Telegram notification")
        return

    status = "✅ PASSED" if exit_code == 0 else "❌ FAILED"
    msg = (
        f"{status} — API Tests (Local Run)\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"Total: {stats['total']}\n"
        f"Passed: {stats['passed']}\n"
        f"Failed: {stats['failed']}\n"
        f"Errors: {stats['errors']}\n"
        f"Skipped: {stats['skipped']}\n"
        f"Time: {stats['time']}s\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"Target: {BASE_URL}\n"
        f"Framework: api-automation-framework"
    )

    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    resp = requests.post(url, json={
        "chat_id": CHAT_ID,
        "text": msg,
    }, timeout=30)

    if resp.status_code == 200:
        print(f"✅ Telegram notification sent to chat {CHAT_ID}")
    else:
        print(f"❌ Telegram failed: {resp.status_code} {resp.text}")


def main():
    print("Running tests...")
    exit_code, xml_path = run_tests()

    if not os.path.exists(xml_path):
        print("❌ JUnit XML not found — tests may have crashed")
        sys.exit(1)

    stats = parse_junit(xml_path)
    print(
        f"Results: {stats['passed']} passed, "
        f"{stats['failed']} failed, {stats['skipped']} skipped "
        f"({stats['time']}s)"
    )

    send_telegram(stats, exit_code)
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
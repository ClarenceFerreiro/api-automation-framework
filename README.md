# API Automation Framework

![CI](https://github.com/ClarenceFerreiro/api-automation-framework/actions/workflows/tests.yml/badge.svg)

Configurable REST API test automation framework — black-box testing for any REST API.

Built with **pytest**, **requests**, **pydantic**, and **python-dotenv**. Point it at any REST API by changing a single `BASE_URL` variable.

---

## Features

- **Smoke tests** — health checks for all major endpoint groups
- **Auth tests** — login, token refresh, current user, invalid credentials
- **CRUD tests** — create, read, update, delete for products, carts, and users
- **Schema validation** — Pydantic models validate response structure
- **Error handling** — 404s, invalid params, edge cases, response time checks
- **HTML reports** — `pytest-html` generates visual test reports
- **CI-ready** — GitHub Actions workflow with artifact upload

## Target API

Currently configured for [DummyJSON](https://dummyjson.com) — a free fake REST API for testing and prototyping.

To retarget the framework:
1. Copy `.env.example` to `.env`
2. Change `BASE_URL` to your API
3. Update credentials (`API_USERNAME`, `API_PASSWORD`)
4. Adjust endpoint paths in test files if needed

## Quick start

```bash
# Clone
git clone https://github.com/ClarenceFerreiro/api-automation-framework.git
cd api-automation-framework

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
.venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt

# Configure
cp .env.example .env
# Edit .env with your API URL and credentials

# Run all tests
PYTHONPATH=src pytest tests/ -v

# Run by category
PYTHONPATH=src pytest -m smoke -v       # Smoke tests only
PYTHONPATH=src pytest -m auth -v         # Auth tests only
PYTHONPATH=src pytest -m crud -v          # CRUD tests only
PYTHONPATH=src pytest -m errors -v        # Error handling tests
PYTHONPATH=src pytest -m schema -v        # Schema validation tests

# Generate HTML report
PYTHONPATH=src pytest tests/ --html=reports/report.html --self-contained-html
```

## Project structure

```
api-automation-framework/
├── src/
│   └── api_client/
│       ├── __init__.py
│       └── client.py              # Configurable REST API client
├── tests/
│   ├── conftest.py                # Shared fixtures (base_client, auth_client)
│   ├── test_smoke.py              # Smoke tests for all endpoints
│   ├── auth/
│   │   └── test_auth.py           # Login, token, current user tests
│   ├── products/
│   │   └── test_products.py       # Product read/CRUD/schema tests
│   ├── carts/
│   │   └── test_carts.py          # Cart read/CRUD tests
│   ├── users/
│   │   └── test_users.py          # User read/CRUD tests
│   └── errors/
│       └── test_errors.py         # Error handling and edge cases
├── .github/workflows/
│   └── tests.yml                  # GitHub Actions CI workflow
├── pyproject.toml                 # Project metadata and pytest config
├── requirements.txt               # Python dependencies
├── .env.example                   # Environment template
└── README.md
```

## Test markers

| Marker    | Description                          |
|-----------|--------------------------------------|
| `smoke`   | Quick health checks                  |
| `auth`    | Authentication and authorization     |
| `crud`    | Create-read-update-delete operations |
| `schema`  | Response schema validation           |
| `errors`  | Error handling and edge cases       |
| `products`| Product endpoint tests              |
| `carts`   | Cart endpoint tests                 |
| `users`   | User endpoint tests                 |

## Configuration

All configuration is via environment variables (or `.env` file):

| Variable        | Default                  | Description                |
|-----------------|--------------------------|----------------------------|
| `BASE_URL`      | `https://dummyjson.com`  | Target API base URL        |
| `API_USERNAME`  | `emilys`                 | Login username             |
| `API_PASSWORD`  | `emilyspass`             | Login password             |

## CI

GitHub Actions runs all 54 tests on every push and PR. HTML reports are uploaded as artifacts.

## Telegram Integration

Three ways to interact with the framework via Telegram:

### 1. CI Notifications

After every GitHub Actions run, a summary is sent to Telegram automatically:

```
✅ PASSED — API Tests (Python 3.11)
━━━━━━━━━━━━━━━━━━━━
Total: 54
Passed: 54
Failed: 0
Errors: 0
Skipped: 0
Time: 8.23s
━━━━━━━━━━━━━━━━━━━━
Run: https://github.com/...
```

### 2. Local Run with Telegram Report

```bash
PYTHONPATH=src python send_report.py
```

Runs all tests locally and sends a summary to Telegram. Requires `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` in `.env`.

### 3. Trigger from Telegram

Send `/testapi` to `@testsQAalertt_bot` — triggers the GitHub Actions workflow remotely and replies with a link to monitor the run.

## Tech stack

- Python 3.11+
- pytest 9.x
- pytest-html 4.x
- requests 2.x
- pydantic 2.x
- python-dotenv 1.x
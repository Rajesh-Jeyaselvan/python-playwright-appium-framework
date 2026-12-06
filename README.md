# python-playwright-appium-framework

Unified Python test automation framework (**Playwright**, **Appium**, **Maestro**, & **REST API**) built with **pytest**, **Page Object Model (POM)**, externalized **YAML locators & test data**, and **Allure reporting**.

---

## Architecture Overview

| Layer | Tool | Target |
|---|---|---|
| **Web UI** | Playwright (Python sync API) + pytest | Chromium / Firefox / WebKit |
| **Mobile UI (code)** | Appium (`UiAutomator2` / `XCUITest`) + pytest | Android & iOS emulators / simulators / real devices |
| **Mobile UI (no-code)** | Maestro (YAML flows) + shell runner | Fast, stable mobile smoke flows |
| **API** | `requests` + pytest | REST APIs |

All layers share:
- One environment-aware configuration (`configs/config.yaml` + `.env`)
- One merged locator store (`configs/locators/*.yaml`)
- One test-data store (`configs/test_data/*.yaml`)
- One logger (`RunLog` -> console + `logs/test_execution.log`)
- One Allure report with journey-ordered suites (`configs/report_structure.yaml`)

---

## Quick Start

### 1. Prerequisites
- **Python 3.10+**
- **Allure CLI** (optional, for serving reports locally)
- **Appium 2.x** + Android SDK / Xcode (only if running mobile tests)
- **Maestro CLI** (only if running `maestro/` flows)

### 2. Setup
```bash
python -m venv venv

# Windows (PowerShell)
.\venv\Scripts\Activate.ps1
# macOS / Linux
source venv/bin/activate

pip install -r requirements.txt
playwright install chromium
```

Copy `.env.example` to `.env` if you want to override credentials or `TEST_ENV` locally:
```bash
cp .env.example .env
```

### 3. Run Tests
```bash
# Web sanity suite (default TEST_ENV=QA)
pytest web/tests -m sanity

# Web regression in parallel
pytest web/tests -m regression -n 4 --dist loadscope

# API tests
pytest api/tests -m api

# Mobile Android tests (requires running Appium server & emulator)
pytest mobile/android/tests -m android

# Mobile iOS tests (requires macOS, Appium server & simulator)
pytest mobile/ios/tests -m ios

# Generate & view Allure report
allure serve reports/allure-results
```

---

## Build Phases Covered
- **Phase 1 (Web Foundation):** Repo skeleton, `ConfigManager`, `RunLog`, Playwright fixtures, `BasePage` + `WebUtils`, `LoginPage` + `test_login.py`, Allure + screenshot-on-failure hook.
- **Phase 2 (Web Scale, CI & API):** `InventoryPage`, `CartPage`, `CheckoutPage`, `report_structure.yaml` journey ordering, `pytest-xdist` parallel execution, GitHub Actions CI, and `APIUtils` + `api/tests/`.
- **Phase 3 (Mobile Appium):** `device_config.yaml`, `AndroidDriver` / `IOSDriver`, `UnifiedMobilePage`, `AndroidMobileUtils` / `IOSMobileUtils`, popup/keyboard handling, and mobile login tests.
- **Phase 4 (Maestro & Multi-Role):** Maestro YAML pages/tests + `run.sh` gate runner and multi-role fixtures (`admin_page` / `user_page`).

---

## Conventions Checklist
- [ ] New selector -> `configs/locators/<platform>.yaml`, unique section prefix.
- [ ] New input/expected value -> `configs/test_data/<feature>.yaml`.
- [ ] New account -> `configs/config.yaml` / `.env`, never hardcoded in code or printed in logs.
- [ ] New page -> extends `BasePage` (web) or `UnifiedMobilePage` (mobile).
- [ ] New test -> real assertion, clear Allure title, correct markers, added to `configs/report_structure.yaml`.
- [ ] Negative tests use dedicated accounts (lockout safety).
- [ ] Before writing an assertion on an error message, probe the real app and copy the exact text.
- [ ] Check the collected test count (`pytest --collect-only`) after adding markers.

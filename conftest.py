"""Root pytest hooks shared across web, mobile, and API suites."""

import json
import os
from datetime import datetime
from pathlib import Path

import allure
import pytest

from common.config_manager import ConfigManager

ALLURE_RESULTS_DIR = Path("reports/allure-results")
SCREENSHOT_DIR = Path("reports/screenshots")

ALLURE_CATEGORIES = [
    {
        "name": "Product Defects (Assertions)",
        "matchedStatuses": ["failed"],
        "messageRegex": ".*AssertionError.*",
    },
    {
        "name": "Timeout & Locator Issues",
        "matchedStatuses": ["broken", "failed"],
        "messageRegex": ".*(TimeoutError|Timeout|waiting for locator).*",
    },
    {
        "name": "API & Network Errors",
        "matchedStatuses": ["broken", "failed"],
        "messageRegex": ".*(ConnectionError|HTTPError|RequestException).*",
    },
]


def _write_allure_metadata() -> None:
    """Write environment.properties, categories.json, and executor.json for Allure."""
    ALLURE_RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    browser_cfg = ConfigManager.get_browser_config()
    env_lines = [
        f"Environment={ConfigManager.get_environment()}",
        f"WebBaseURL={ConfigManager.get_url('base_url')}",
        f"APIBaseURL={ConfigManager.get_api_base_url()}",
        f"Browser={browser_cfg.get('type', 'chromium')}",
        f"Headless={browser_cfg.get('headless', False)}",
    ]
    (ALLURE_RESULTS_DIR / "environment.properties").write_text(
        "\n".join(env_lines) + "\n", encoding="utf-8"
    )

    (ALLURE_RESULTS_DIR / "categories.json").write_text(
        json.dumps(ALLURE_CATEGORIES, indent=2), encoding="utf-8"
    )

    is_ci = os.getenv("GITHUB_ACTIONS", "").lower() == "true"
    repo = os.getenv("GITHUB_REPOSITORY", "")
    run_id = os.getenv("GITHUB_RUN_ID", "")
    run_number = os.getenv("GITHUB_RUN_NUMBER", "local")
    build_url = (
        f"https://github.com/{repo}/actions/runs/{run_id}"
        if is_ci and repo and run_id
        else ""
    )
    executor = {
        "name": "GitHub Actions" if is_ci else "Local Runner",
        "type": "github" if is_ci else "local",
        "buildName": f"Run #{run_number}" if is_ci else "Local pytest",
        "buildOrder": int(run_number) if run_number.isdigit() else 1,
        "buildUrl": build_url,
    }
    (ALLURE_RESULTS_DIR / "executor.json").write_text(
        json.dumps(executor, indent=2), encoding="utf-8"
    )


def pytest_sessionfinish(session, exitstatus):
    """Populate Allure environment, categories, and executor files after test run."""
    try:
        _write_allure_metadata()
    except Exception:
        pass


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Capture and attach a screenshot to Allure whenever a test call fails."""
    outcome = yield
    report = outcome.get_result()

    if report.when != "call" or not report.failed:
        return

    SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_name = item.name.replace("/", "_").replace(" ", "_")

    # Web (Playwright page fixtures)
    for fixture_name in ("page", "user_page", "admin_page"):
        page = item.funcargs.get(fixture_name)
        if page is not None:
            try:
                screenshot_path = SCREENSHOT_DIR / f"{safe_name}_{timestamp}.png"
                png_bytes = page.screenshot(path=str(screenshot_path), full_page=True)
                allure.attach(
                    png_bytes,
                    name=f"failure_{fixture_name}",
                    attachment_type=allure.attachment_type.PNG,
                )
                return
            except Exception:
                pass

    # Mobile (Appium driver fixtures)
    for driver_name in ("android_driver", "ios_driver"):
        driver = item.funcargs.get(driver_name)
        if driver is not None:
            try:
                screenshot_path = SCREENSHOT_DIR / f"{safe_name}_{timestamp}.png"
                driver.save_screenshot(str(screenshot_path))
                allure.attach(
                    screenshot_path.read_bytes(),
                    name=f"failure_{driver_name}",
                    attachment_type=allure.attachment_type.PNG,
                )
                return
            except Exception:
                pass

"""Root pytest hooks shared across web, mobile, and API suites."""

from datetime import datetime
from pathlib import Path

import allure
import pytest

from common.config_manager import ConfigManager

ALLURE_RESULTS_DIR = Path("reports/allure-results")
SCREENSHOT_DIR = Path("reports/screenshots")


def pytest_sessionfinish(session, exitstatus):
    """Write Allure environment.properties at the end of a test run."""
    try:
        ALLURE_RESULTS_DIR.mkdir(parents=True, exist_ok=True)
        browser_cfg = ConfigManager.get_browser_config()
        env_file = ALLURE_RESULTS_DIR / "environment.properties"
        lines = [
            f"Environment={ConfigManager.get_environment()}",
            f"WebBaseURL={ConfigManager.get_url('base_url')}",
            f"Browser={browser_cfg.get('type', 'chromium')}",
            f"Headless={browser_cfg.get('headless', False)}",
        ]
        env_file.write_text("\n".join(lines) + "\n", encoding="utf-8")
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

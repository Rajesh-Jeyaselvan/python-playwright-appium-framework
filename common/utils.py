"""Shared YAML loaders, Playwright WebUtils, and requests APIUtils."""

from pathlib import Path
from typing import Any

import allure
import requests
import yaml
from playwright.sync_api import Locator, Page

from common.config_manager import ConfigManager
from common.logger import RunLog

LOCATORS_DIR = Path("configs/locators")
TEST_DATA_DIR = Path("configs/test_data")
REPORT_STRUCTURE_PATH = Path("configs/report_structure.yaml")


class ConfigLoader:
    """Cached loaders for locators, test data, and report structure YAML files."""

    _locators_cache: dict[str, Any] | None = None
    _test_data_cache: dict[str, dict[str, Any]] = {}

    @classmethod
    def load_yaml(cls, path: Path) -> dict[str, Any]:
        """Load any YAML file safely."""
        with path.open("r", encoding="utf-8") as f:
            return yaml.safe_load(f) or {}

    @classmethod
    def load_locators(cls) -> dict[str, Any]:
        """Merge all configs/locators/*.yaml files, warning on duplicate sections."""
        if cls._locators_cache is not None:
            return cls._locators_cache

        log = RunLog.get_logger("ConfigLoader")
        merged: dict[str, Any] = {}
        for yaml_file in sorted(LOCATORS_DIR.glob("*.yaml")):
            data = cls.load_yaml(yaml_file)
            for section, entries in data.items():
                if section in merged:
                    log.warning(
                        "Duplicate locator section '%s' in %s; overwriting previous.",
                        section,
                        yaml_file.name,
                    )
                merged[section] = entries

        cls._locators_cache = merged
        return cls._locators_cache

    @classmethod
    def load_test_data(cls, name: str) -> dict[str, Any]:
        """Load configs/test_data/<name>.yaml with caching."""
        if name not in cls._test_data_cache:
            path = TEST_DATA_DIR / f"{name}.yaml"
            cls._test_data_cache[name] = cls.load_yaml(path)
        return cls._test_data_cache[name]

    @classmethod
    def load_report_structure(cls) -> dict[str, Any]:
        """Load configs/report_structure.yaml."""
        return cls.load_yaml(REPORT_STRUCTURE_PATH)


class WebUtils:
    """Playwright wrapper with logging, default timeouts, and Allure screenshots."""

    def __init__(self, page: Page) -> None:
        self.page = page
        self.log = RunLog.get_logger("WebUtils")
        waits = ConfigManager.get_waits_config()
        self.timeout_ms = int(waits.get("default_timeout", 30)) * 1000

    def locator(self, selector: str) -> Locator:
        """Return a Playwright Locator for the given selector."""
        return self.page.locator(selector)

    def navigate_to(self, url: str) -> None:
        """Navigate to a URL and wait for DOM content loaded."""
        self.log.info("Navigating to %s", url)
        self.page.goto(url, wait_until="domcontentloaded", timeout=self.timeout_ms)

    def click(self, selector: str) -> None:
        """Wait for visibility and click an element."""
        self.log.debug("Clicking element: %s", selector)
        loc = self.locator(selector)
        loc.wait_for(state="visible", timeout=self.timeout_ms)
        loc.click(timeout=self.timeout_ms)

    def fill(self, selector: str, value: str, mask_log: bool = False) -> None:
        """Clear and fill an input element."""
        display_val = "***" if mask_log else value
        self.log.debug("Filling '%s' with '%s'", selector, display_val)
        loc = self.locator(selector)
        loc.wait_for(state="visible", timeout=self.timeout_ms)
        loc.fill(value, timeout=self.timeout_ms)

    def get_text(self, selector: str) -> str:
        """Return trimmed inner text of an element."""
        loc = self.locator(selector)
        loc.wait_for(state="visible", timeout=self.timeout_ms)
        return loc.inner_text(timeout=self.timeout_ms).strip()

    def get_all_texts(self, selector: str) -> list[str]:
        """Return trimmed inner text for all matching elements."""
        return [el.inner_text().strip() for el in self.locator(selector).all()]

    def get_count(self, selector: str) -> int:
        """Return the number of elements matching selector."""
        return self.locator(selector).count()

    def is_visible(self, selector: str, timeout_ms: int | None = None) -> bool:
        """Check whether an element becomes visible within timeout."""
        effective_timeout = self.timeout_ms if timeout_ms is None else timeout_ms
        try:
            self.locator(selector).wait_for(state="visible", timeout=effective_timeout)
            return True
        except Exception:
            return False

    def is_enabled(self, selector: str) -> bool:
        """Return whether an element is enabled."""
        return self.locator(selector).is_enabled(timeout=self.timeout_ms)

    def wait_for_element(self, selector: str, state: str = "visible") -> None:
        """Wait for an element to reach a given state."""
        self.locator(selector).wait_for(state=state, timeout=self.timeout_ms)

    def wait_for_url(self, url_pattern: str) -> None:
        """Wait until page URL matches a substring or pattern."""
        self.page.wait_for_url(url_pattern, timeout=self.timeout_ms)

    def wait_for_text(self, selector: str, expected_text: str) -> None:
        """Wait until selector contains expected_text."""
        self.locator(selector).filter(has_text=expected_text).wait_for(
            state="visible", timeout=self.timeout_ms
        )

    def select_option(self, selector: str, value: str) -> None:
        """Select a dropdown option by value."""
        self.log.debug("Selecting option '%s' on %s", value, selector)
        self.locator(selector).select_option(value, timeout=self.timeout_ms)

    def check_checkbox(self, selector: str) -> None:
        """Check a checkbox if not already checked."""
        self.locator(selector).check(timeout=self.timeout_ms)

    def hover(self, selector: str) -> None:
        """Hover over an element."""
        self.locator(selector).hover(timeout=self.timeout_ms)

    def scroll_to_element(self, selector: str) -> None:
        """Scroll element into view if needed."""
        self.locator(selector).scroll_into_view_if_needed(timeout=self.timeout_ms)

    def attach_screenshot(self, name: str = "screenshot") -> None:
        """Capture full-page screenshot and attach to Allure report."""
        png_bytes = self.page.screenshot(full_page=True)
        allure.attach(png_bytes, name=name, attachment_type=allure.attachment_type.PNG)


class APIUtils:
    """Thin requests.Session wrapper with base URL, logging, and JSON defaults."""

    def __init__(self, base_url: str, timeout: int = 30) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.log = RunLog.get_logger("APIUtils")
        self.session = requests.Session()
        self.session.headers.update(
            {"Content-Type": "application/json", "Accept": "application/json"}
        )

    def set_auth_cookie(self, token: str) -> None:
        """Attach token cookie for authenticated requests."""
        self.session.cookies.set("token", token)

    def set_bearer_token(self, token: str) -> None:
        """Attach Authorization Bearer header."""
        self.session.headers.update({"Authorization": f"Bearer {token}"})

    def _url(self, endpoint: str) -> str:
        return f"{self.base_url}/{endpoint.lstrip('/')}"

    def request(self, method: str, endpoint: str, **kwargs: Any) -> requests.Response:
        """Execute HTTP request with logging, timeout, and Allure attachment."""
        url = self._url(endpoint)
        kwargs.setdefault("timeout", self.timeout)
        self.log.info("API %s %s", method.upper(), url)
        response = self.session.request(method, url, **kwargs)
        self.log.debug("Response %s: %s", response.status_code, response.text[:500])

        req_payload = kwargs.get("json") or kwargs.get("data")
        if req_payload is not None:
            allure.attach(
                str(req_payload),
                name=f"API Request: {method.upper()} {endpoint}",
                attachment_type=allure.attachment_type.TEXT,
            )
        allure.attach(
            f"Status: {response.status_code}\n{response.text[:2000]}",
            name=f"API Response: {response.status_code}",
            attachment_type=allure.attachment_type.TEXT,
        )
        return response

    def get(self, endpoint: str, **kwargs: Any) -> requests.Response:
        return self.request("GET", endpoint, **kwargs)

    def post(self, endpoint: str, **kwargs: Any) -> requests.Response:
        return self.request("POST", endpoint, **kwargs)

    def put(self, endpoint: str, **kwargs: Any) -> requests.Response:
        return self.request("PUT", endpoint, **kwargs)

    def patch(self, endpoint: str, **kwargs: Any) -> requests.Response:
        return self.request("PATCH", endpoint, **kwargs)

    def delete(self, endpoint: str, **kwargs: Any) -> requests.Response:
        return self.request("DELETE", endpoint, **kwargs)

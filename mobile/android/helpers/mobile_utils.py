"""Android mobile interaction utilities."""

from typing import Any

from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from common.config_manager import ConfigManager
from common.logger import RunLog


class AndroidMobileUtils:
    """Tap, type, scroll, keyboard, and popup helpers for Android."""

    def __init__(self, driver: Any) -> None:
        self.driver = driver
        self.log = RunLog.get_logger("AndroidMobileUtils")
        timeout = int(ConfigManager.get_waits_config().get("default_timeout", 30))
        self.wait = WebDriverWait(driver, timeout)

    @staticmethod
    def parse_locator(locator: str) -> tuple[str, str]:
        """Parse 'prefix=value' locator syntax into AppiumBy tuple."""
        if locator.startswith("accessibility_id="):
            return AppiumBy.ACCESSIBILITY_ID, locator.split("=", 1)[1]
        if locator.startswith("id="):
            return AppiumBy.ID, locator.split("=", 1)[1]
        if locator.startswith("xpath="):
            return AppiumBy.XPATH, locator.split("=", 1)[1]
        return AppiumBy.XPATH, locator

    def wait_for_element(self, locator: str) -> Any:
        by, value = self.parse_locator(locator)
        return self.wait.until(EC.visibility_of_element_located((by, value)))

    def tap(self, locator: str) -> None:
        self.log.debug("Android tap: %s", locator)
        self.wait_for_element(locator).click()

    def type_text(self, locator: str, text: str, mask_log: bool = False) -> None:
        self.log.debug("Android type into %s: %s", locator, "***" if mask_log else text)
        el = self.wait_for_element(locator)
        el.clear()
        el.send_keys(text)

    def get_text(self, locator: str) -> str:
        return self.wait_for_element(locator).text.strip()

    def is_visible(self, locator: str) -> bool:
        """Return True if element is visible within wait timeout."""
        try:
            self.wait_for_element(locator)
            return True
        except Exception:
            return False

    def hide_keyboard(self) -> None:
        """Hide soft keyboard only if currently shown."""
        try:
            if self.driver.is_keyboard_shown():
                self.driver.hide_keyboard()
        except Exception:
            pass

    def dismiss_system_popups(self) -> None:
        """Dismiss common Android permission alerts if visible."""
        for text in ("Allow", "While using the app", "OK", "Skip"):
            try:
                els = self.driver.find_elements(
                    AppiumBy.XPATH, f"//*[@text='{text}']"
                )
                if els:
                    els[0].click()
            except Exception:
                pass

"""UnifiedMobilePage shared by Android and iOS page objects."""

from typing import Any

from common.utils import ConfigLoader
from mobile.android.helpers.mobile_utils import AndroidMobileUtils
from mobile.ios.helpers.mobile_utils import IOSMobileUtils


class UnifiedMobilePage:
    """Single page object base supporting both Android and iOS drivers."""

    ios_prefix = ""
    android_prefix = ""

    def __init__(self, driver: Any) -> None:
        self.driver = driver
        platform_name = str(driver.capabilities.get("platformName", "")).lower()
        self.platform = "ios" if platform_name == "ios" else "android"
        self.utils = (
            IOSMobileUtils(driver)
            if self.platform == "ios"
            else AndroidMobileUtils(driver)
        )
        self.locators = ConfigLoader.load_locators()

    def section(self) -> str:
        """Return platform-specific locator section prefix."""
        return self.ios_prefix if self.platform == "ios" else self.android_prefix

    def loc(self, key: str) -> str:
        """Resolve platform-specific locator string."""
        return self.locators[self.section()][key]

    def dismiss_popups(self) -> None:
        """Dismiss common OS permission / rating / onboarding popups if present."""
        self.utils.dismiss_system_popups()

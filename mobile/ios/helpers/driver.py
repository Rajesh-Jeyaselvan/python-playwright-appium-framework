"""iOS Appium driver helper."""

from typing import Any

from appium import webdriver
from appium.options.ios import XCUITestOptions

from common.config_manager import ConfigManager
from common.logger import RunLog


class IOSDriver:
    """Manages XCUITest Appium session lifecycle."""

    def __init__(self, device_type: str = "simulator") -> None:
        self.device_type = device_type
        self.driver: Any = None
        self.log = RunLog.get_logger("IOSDriver")

    def start(self) -> Any:
        """Build XCUITestOptions from device_config.yaml and start session."""
        cfg = ConfigManager.get_device_config("ios", self.device_type)
        server_url = ConfigManager.get_appium_server_url()

        options = XCUITestOptions()
        options.platform_name = cfg.get("platform_name", "iOS")
        options.automation_name = cfg.get("automation_name", "XCUITest")
        options.device_name = cfg.get("device_name", "iPhone 15")
        if cfg.get("platform_version"):
            options.platform_version = cfg["platform_version"]
        if cfg.get("udid"):
            options.udid = cfg["udid"]
        if cfg.get("app_path"):
            options.app = cfg["app_path"]
        if cfg.get("bundle_id"):
            options.bundle_id = cfg["bundle_id"]
        options.no_reset = bool(cfg.get("no_reset", True))
        options.new_command_timeout = int(cfg.get("new_command_timeout", 120))

        self.log.info("Starting iOS Appium session (%s)...", self.device_type)
        self.driver = webdriver.Remote(server_url, options=options)
        return self.driver

    def stop(self) -> None:
        """Quit the active Appium session."""
        if self.driver is not None:
            self.log.info("Stopping iOS Appium session.")
            self.driver.quit()
            self.driver = None

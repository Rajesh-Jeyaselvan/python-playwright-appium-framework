"""Android Appium driver helper."""

from typing import Any

from appium import webdriver
from appium.options.android import UiAutomator2Options

from common.config_manager import ConfigManager
from common.logger import RunLog


class AndroidDriver:
    """Manages UiAutomator2 Appium session lifecycle."""

    def __init__(self, device_type: str = "emulator") -> None:
        self.device_type = device_type
        self.driver: Any = None
        self.log = RunLog.get_logger("AndroidDriver")

    def start(self) -> Any:
        """Build UiAutomator2Options from device_config.yaml and start session."""
        cfg = ConfigManager.get_device_config("android", self.device_type)
        server_url = ConfigManager.get_appium_server_url()

        options = UiAutomator2Options()
        options.platform_name = cfg.get("platform_name", "Android")
        options.automation_name = cfg.get("automation_name", "UiAutomator2")
        options.device_name = cfg.get("device_name", "emulator-5554")
        if cfg.get("udid"):
            options.udid = cfg["udid"]
        if cfg.get("app_path"):
            options.app = cfg["app_path"]
        if cfg.get("app_package"):
            options.app_package = cfg["app_package"]
        if cfg.get("app_activity"):
            options.app_activity = cfg["app_activity"]
        options.no_reset = bool(cfg.get("no_reset", True))
        options.new_command_timeout = int(cfg.get("new_command_timeout", 120))

        self.log.info("Starting Android Appium session (%s)...", self.device_type)
        self.driver = webdriver.Remote(server_url, options=options)
        self.driver.update_settings({"waitForIdleTimeout": 500})
        return self.driver

    def stop(self) -> None:
        """Quit the active Appium session."""
        if self.driver is not None:
            self.log.info("Stopping Android Appium session.")
            self.driver.quit()
            self.driver = None

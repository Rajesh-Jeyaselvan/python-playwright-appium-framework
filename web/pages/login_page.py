"""Login page object for the web application."""

import allure

from common.config_manager import ConfigManager
from web.pages.base_page import BasePage


class LoginPage(BasePage):
    """Page object for login and logout actions."""

    S = "WebLogin"

    @allure.step("Open web login page")
    def open(self) -> None:
        """Navigate to the configured web base URL."""
        self.utils.navigate_to(ConfigManager.get_url("base_url"))

    @allure.step("Open web path '{path}'")
    def open_path(self, path: str) -> None:
        """Navigate to a relative path under the configured web base URL."""
        base_url = ConfigManager.get_url("base_url").rstrip("/")
        self.utils.navigate_to(f"{base_url}/{path.lstrip('/')}")

    @allure.step("Log in as {account}")
    def login(self, account: str) -> None:
        """Log in using an account key from configs/config.yaml."""
        creds = ConfigManager.get_credentials(account)
        self.login_with_values(creds["username"], creds["password"])

    @allure.step("Submit login credentials")
    def login_with_values(self, username: str, password: str) -> None:
        """Log in using explicit username and password strings."""
        self.utils.fill(self.loc(self.S, "inputUsername"), username)
        self.utils.fill(self.loc(self.S, "inputPassword"), password, mask_log=True)
        self.utils.click(self.loc(self.S, "btnLogin"))

    def error_text(self) -> str:
        """Return visible login error banner text."""
        return self.utils.get_text(self.loc(self.S, "errorText"))

    def is_error_visible(self, timeout_ms: int = 2000) -> bool:
        """Check whether the login error banner is visible."""
        return self.utils.is_visible(self.loc(self.S, "errorText"), timeout_ms=timeout_ms)

    @allure.step("Dismiss login error banner")
    def dismiss_error(self) -> None:
        """Close the login error banner."""
        self.utils.click(self.loc(self.S, "errorCloseBtn"))

    def is_login_enabled(self) -> bool:
        """Check whether the login button is enabled."""
        return self.utils.is_enabled(self.loc(self.S, "btnLogin"))

    def is_logged_in(self) -> bool:
        """Verify navigation reached the inventory screen."""
        return "inventory.html" in self.page.url

    @allure.step("Log out from application")
    def logout(self) -> None:
        """Open sidebar menu and log out."""
        self.utils.click(self.loc(self.S, "btnMenu"))
        self.utils.click(self.loc(self.S, "lnkLogout"))

    @allure.step("Reset application state from sidebar menu")
    def reset_app_state(self) -> None:
        """Open sidebar menu, reset app state, and close menu."""
        self.utils.click(self.loc(self.S, "btnMenu"))
        self.utils.click(self.loc(self.S, "lnkResetApp"))
        self.utils.click(self.loc(self.S, "btnCloseMenu"))

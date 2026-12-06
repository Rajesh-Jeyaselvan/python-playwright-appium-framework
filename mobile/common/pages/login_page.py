"""Shared mobile login page object for Android and iOS."""

from common.config_manager import ConfigManager
from mobile.common.pages.base_page import UnifiedMobilePage


class MobileLoginPage(UnifiedMobilePage):
    """Cross-platform login screen page object."""

    android_prefix = "AndroidLogin"
    ios_prefix = "IosLogin"

    def open_login_from_menu(self) -> None:
        """Open navigation menu and tap Login."""
        self.utils.tap(self.loc("btnMenu"))
        self.utils.tap(self.loc("menuLoginItem"))

    def login(self, account: str) -> None:
        """Log in using an account key from configs/config.yaml."""
        creds = ConfigManager.get_credentials(account)
        self.login_with_values(creds["username"], creds["password"])

    def login_with_values(self, username: str, password: str) -> None:
        """Enter credentials and submit login form."""
        self.utils.type_text(self.loc("inputUsername"), username)
        self.utils.type_text(self.loc("inputPassword"), password, mask_log=True)
        self.utils.hide_keyboard()
        self.utils.tap(self.loc("btnLogin"))

    def error_text(self) -> str:
        """Return visible login error text."""
        return self.utils.get_text(self.loc("errorText"))

    def logout(self) -> None:
        """Open menu and log out."""
        self.utils.tap(self.loc("btnMenu"))
        self.utils.tap(self.loc("menuLogoutItem"))
        self.utils.tap(self.loc("btnConfirmLogout"))

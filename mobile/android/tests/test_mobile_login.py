"""Android mobile login tests using UnifiedMobilePage."""

import allure
import pytest

from mobile.common.pages.login_page import MobileLoginPage


@allure.feature("Mobile Login - Android")
@pytest.mark.android
@pytest.mark.device_type("emulator")
class TestAndroidLogin:
    """Android login positive and negative flows."""

    @allure.title("Android - Valid login and logout")
    @pytest.mark.sanity
    def test_valid_login_and_logout(self, android_driver):
        login_page = MobileLoginPage(android_driver)
        login_page.dismiss_popups()
        login_page.open_login_from_menu()
        login_page.login("StandardUser")
        login_page.logout()

    @allure.title("Android - Wrong password shows error")
    @pytest.mark.negative
    def test_invalid_password_shows_error(self, android_driver):
        login_page = MobileLoginPage(android_driver)
        login_page.dismiss_popups()
        login_page.open_login_from_menu()
        login_page.login("WrongPassword")
        assert len(login_page.error_text()) > 0

"""iOS mobile login tests using UnifiedMobilePage."""

import allure
import pytest

from mobile.common.pages.login_page import MobileLoginPage


@allure.feature("Mobile Login - iOS")
@pytest.mark.ios
@pytest.mark.device_type("simulator")
class TestIOSLogin:
    """iOS login positive and negative flows."""

    @allure.title("iOS - Valid login and logout")
    @pytest.mark.sanity
    def test_valid_login_and_logout(self, ios_driver):
        login_page = MobileLoginPage(ios_driver)
        login_page.dismiss_popups()
        login_page.open_login_from_menu()
        login_page.login("StandardUser")
        login_page.logout()

    @allure.title("iOS - Wrong password shows error")
    @pytest.mark.negative
    def test_invalid_password_shows_error(self, ios_driver):
        login_page = MobileLoginPage(ios_driver)
        login_page.dismiss_popups()
        login_page.open_login_from_menu()
        login_page.login("WrongPassword")
        assert len(login_page.error_text()) > 0

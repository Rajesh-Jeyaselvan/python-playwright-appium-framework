"""iOS mobile login positive and negative tests."""

import allure
import pytest

from mobile.common.pages.login_page import MobileLoginPage


@allure.parent_suite("Mobile - iOS")
@allure.feature("iOS Login")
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
    @pytest.mark.regression
    def test_invalid_password_shows_error(self, ios_driver):
        login_page = MobileLoginPage(ios_driver)
        login_page.dismiss_popups()
        login_page.open_login_from_menu()
        login_page.login("WrongPassword")
        assert len(login_page.error_text()) > 0

    @allure.title("iOS - Locked user shows error")
    @pytest.mark.negative
    @pytest.mark.regression
    def test_locked_user_shows_error(self, ios_driver):
        login_page = MobileLoginPage(ios_driver)
        login_page.dismiss_popups()
        login_page.open_login_from_menu()
        login_page.login("LockedUser")
        assert len(login_page.error_text()) > 0

    @allure.title("iOS - Empty username shows validation error")
    @pytest.mark.negative
    @pytest.mark.regression
    def test_empty_username_shows_error(self, ios_driver):
        login_page = MobileLoginPage(ios_driver)
        login_page.dismiss_popups()
        login_page.open_login_from_menu()
        login_page.login_with_values("", "")
        assert login_page.utils.is_visible(login_page.loc("usernameErrorText"))

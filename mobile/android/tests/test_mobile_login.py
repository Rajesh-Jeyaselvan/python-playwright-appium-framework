"""Android mobile login positive and negative tests."""

import allure
import pytest

from mobile.common.pages.login_page import MobileLoginPage


@allure.parent_suite("Mobile - Android")
@allure.feature("Android Login")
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
    @pytest.mark.regression
    def test_invalid_password_shows_error(self, android_driver):
        login_page = MobileLoginPage(android_driver)
        login_page.dismiss_popups()
        login_page.open_login_from_menu()
        login_page.login("WrongPassword")
        assert len(login_page.error_text()) > 0

    @allure.title("Android - Locked user shows error")
    @pytest.mark.negative
    @pytest.mark.regression
    def test_locked_user_shows_error(self, android_driver):
        login_page = MobileLoginPage(android_driver)
        login_page.dismiss_popups()
        login_page.open_login_from_menu()
        login_page.login("LockedUser")
        assert len(login_page.error_text()) > 0

    @allure.title("Android - Empty username shows validation error")
    @pytest.mark.negative
    @pytest.mark.regression
    def test_empty_username_shows_error(self, android_driver):
        login_page = MobileLoginPage(android_driver)
        login_page.dismiss_popups()
        login_page.open_login_from_menu()
        login_page.login_with_values("", "")
        assert login_page.utils.is_visible(login_page.loc("usernameErrorText"))

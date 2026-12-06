"""Web login positive and negative test suite."""

import allure
import pytest

from common.utils import ConfigLoader
from web.pages.login_page import LoginPage

LOGIN_DATA = ConfigLoader.load_test_data("login_data")


@allure.feature("Login")
@pytest.mark.web
@pytest.mark.sanity
@pytest.mark.ci
class TestLogin:
    """Positive authentication flows."""

    @allure.title("Login - Valid {role} login and logout")
    @pytest.mark.parametrize("role", ["StandardUser", "AdminUser"])
    def test_valid_login_then_logout(self, page, role):
        login_page = LoginPage(page)
        login_page.open()
        login_page.login(role)

        assert login_page.is_logged_in(), f"{role} should land on inventory page"
        login_page.logout()
        assert login_page.is_login_enabled(), "Login button should be visible after logout"


@allure.feature("Login")
@pytest.mark.web
@pytest.mark.negative
@pytest.mark.regression
class TestLoginNegative:
    """Negative authentication flows."""

    @allure.title("Login - Wrong password shows error message")
    @pytest.mark.sanity
    @pytest.mark.ci
    def test_wrong_password_shows_error(self, page):
        login_page = LoginPage(page)
        login_page.open()
        login_page.login("WrongPassword")

        assert LOGIN_DATA["expected_errors"]["wrong_password"] in login_page.error_text()

    @allure.title("Login - Locked out user is blocked")
    def test_locked_user_shows_error(self, page):
        login_page = LoginPage(page)
        login_page.open()
        login_page.login("LockedUser")

        assert LOGIN_DATA["expected_errors"]["locked_user"] in login_page.error_text()

    @allure.title("Login - Empty username shows required error")
    def test_empty_username_shows_error(self, page):
        login_page = LoginPage(page)
        login_page.open()
        login_page.login_with_values("", "")

        assert LOGIN_DATA["expected_errors"]["empty_username"] in login_page.error_text()

    @allure.title("Login - Empty password shows required error")
    def test_empty_password_shows_error(self, page):
        login_page = LoginPage(page)
        login_page.open()
        login_page.login_with_values("standard_user", "")

        assert LOGIN_DATA["expected_errors"]["empty_password"] in login_page.error_text()

    @allure.title("Login - Invalid username format: {case[description]}")
    @pytest.mark.parametrize(
        "case",
        LOGIN_DATA["invalid_emails"],
        ids=lambda c: c["description"],
    )
    def test_invalid_email_format_shows_error(self, page, case):
        login_page = LoginPage(page)
        login_page.open()
        login_page.login_with_values(case["username"], case["password"])

        assert LOGIN_DATA["expected_errors"]["wrong_password"] in login_page.error_text()

    @allure.title("Login - Unauthenticated access to inventory redirects with error")
    def test_unauthenticated_inventory_access_shows_error(self, page):
        login_page = LoginPage(page)
        login_page.open_path("inventory.html")

        assert not login_page.is_logged_in()
        assert LOGIN_DATA["expected_errors"]["auth_required_inventory"] in login_page.error_text()

    @allure.title("Login - Error banner can be dismissed")
    def test_dismiss_login_error_banner(self, page):
        login_page = LoginPage(page)
        login_page.open()
        login_page.login("WrongPassword")

        assert login_page.is_error_visible()
        login_page.dismiss_error()
        assert not login_page.is_error_visible(timeout_ms=1000)

"""End-to-end web smoke flow: Login -> Home -> Add to Cart -> Order -> Logout."""

import allure
import pytest

from common.utils import ConfigLoader
from web.pages.cart_page import CartPage
from web.pages.checkout_page import CheckoutPage
from web.pages.inventory_page import InventoryPage
from web.pages.login_page import LoginPage

INVENTORY_DATA = ConfigLoader.load_test_data("inventory_data")


@allure.feature("End-to-End Smoke Flow")
@allure.severity(allure.severity_level.BLOCKER)
@pytest.mark.web
@pytest.mark.sanity
@pytest.mark.ci
class TestSmokeE2E:
    """Full user journey smoke test on SauceDemo."""

    @allure.title("Smoke E2E - Login, browse home, add to cart, place order, and logout")
    @allure.description(
        "Verifies the complete critical user path: valid login, home catalog "
        "verification, adding two products to cart, completing checkout, "
        "returning home, and logging out."
    )
    def test_complete_purchase_and_logout_smoke_flow(self, page):
        login_page = LoginPage(page)
        inventory_page = InventoryPage(page)
        cart_page = CartPage(page)
        checkout_page = CheckoutPage(page)

        products = [
            INVENTORY_DATA["products"]["backpack"],
            INVENTORY_DATA["products"]["bike_light"],
        ]
        customer = INVENTORY_DATA["checkout_customer"]
        expected = INVENTORY_DATA["expected_messages"]

        with allure.step("1. Open app and log in as StandardUser"):
            login_page.open()
            login_page.login("StandardUser")
            assert login_page.is_logged_in(), "User should reach inventory home page"

        with allure.step("2. Verify Home / Products page"):
            assert inventory_page.get_title() == expected["home_title"]
            items = inventory_page.get_item_names()
            assert len(items) == expected["expected_item_count"]

        with allure.step("3. Add products to cart and verify badge count"):
            for product in products:
                inventory_page.add_to_cart_by_name(product)
            assert inventory_page.get_cart_count() == len(products)

        with allure.step("4. Open cart and verify added items"):
            inventory_page.go_to_cart()
            cart_items = cart_page.get_cart_items()
            for product in products:
                assert product in cart_items

        with allure.step("5. Complete checkout and verify order confirmation"):
            cart_page.proceed_to_checkout()
            checkout_page.fill_customer_info(
                customer["first_name"],
                customer["last_name"],
                customer["postal_code"],
            )
            checkout_page.continue_checkout()
            checkout_page.finish_checkout()
            assert checkout_page.get_confirmation_header() == expected["order_complete"]
            checkout_page.utils.attach_screenshot("order_confirmation")

        with allure.step("6. Return home and log out"):
            checkout_page.back_to_home()
            assert inventory_page.get_cart_count() == 0
            login_page.logout()
            assert login_page.is_login_enabled()

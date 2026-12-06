"""Web end-to-end checkout test suite."""

import allure
import pytest

from common.utils import ConfigLoader
from web.pages.cart_page import CartPage
from web.pages.checkout_page import CheckoutPage
from web.pages.inventory_page import InventoryPage

INVENTORY_DATA = ConfigLoader.load_test_data("inventory_data")


@allure.feature("Checkout")
@pytest.mark.web
@pytest.mark.regression
class TestCheckout:
    """Order checkout positive and validation tests."""

    @allure.title("Checkout - Complete order end-to-end")
    @pytest.mark.sanity
    @pytest.mark.ci
    def test_complete_checkout_success(self, admin_page):
        inventory = InventoryPage(admin_page)
        product = INVENTORY_DATA["products"]["backpack"]
        customer = INVENTORY_DATA["checkout_customer"]

        inventory.add_to_cart_by_name(product)
        inventory.go_to_cart()

        cart = CartPage(admin_page)
        cart.proceed_to_checkout()

        checkout = CheckoutPage(admin_page)
        checkout.fill_customer_info(
            customer["first_name"], customer["last_name"], customer["postal_code"]
        )
        checkout.continue_checkout()
        checkout.finish_checkout()

        assert (
            checkout.get_confirmation_header()
            == INVENTORY_DATA["expected_messages"]["order_complete"]
        )

    @allure.title("Checkout - Order summary total equals subtotal plus tax")
    def test_checkout_order_summary_totals(self, user_page):
        inventory = InventoryPage(user_page)
        customer = INVENTORY_DATA["checkout_customer"]

        inventory.add_to_cart_by_name(INVENTORY_DATA["products"]["backpack"])
        inventory.go_to_cart()

        cart = CartPage(user_page)
        cart.proceed_to_checkout()

        checkout = CheckoutPage(user_page)
        checkout.fill_customer_info(
            customer["first_name"], customer["last_name"], customer["postal_code"]
        )
        checkout.continue_checkout()

        subtotal, tax, total = checkout.get_summary_amounts()
        assert round(subtotal + tax, 2) == round(total, 2)

    @allure.title("Checkout - Cancel returns user to cart page")
    def test_cancel_checkout_returns_to_cart(self, user_page):
        inventory = InventoryPage(user_page)
        inventory.add_to_cart_by_name(INVENTORY_DATA["products"]["backpack"])
        inventory.go_to_cart()

        cart = CartPage(user_page)
        cart.proceed_to_checkout()

        checkout = CheckoutPage(user_page)
        checkout.cancel_checkout()
        assert "cart.html" in user_page.url

    @allure.title("Checkout - Validation error for {case[description]}")
    @pytest.mark.negative
    @pytest.mark.parametrize(
        "case",
        INVENTORY_DATA["invalid_checkout_cases"],
        ids=lambda c: c["description"],
    )
    def test_checkout_missing_required_fields_shows_error(self, user_page, case):
        inventory = InventoryPage(user_page)
        inventory.add_to_cart_by_name(INVENTORY_DATA["products"]["backpack"])
        inventory.go_to_cart()

        cart = CartPage(user_page)
        cart.proceed_to_checkout()

        checkout = CheckoutPage(user_page)
        checkout.fill_customer_info(
            case["first_name"], case["last_name"], case["postal_code"]
        )
        checkout.continue_checkout()

        assert case["expected_error"] in checkout.get_error_text()

"""Web end-to-end checkout test suite."""

import allure
import pytest

from common.utils import ConfigLoader
from web.pages.cart_page import CartPage
from web.pages.checkout_page import CheckoutPage
from web.pages.inventory_page import InventoryPage

INVENTORY_DATA = ConfigLoader.load_test_data("inventory_data")


def _start_checkout(page, products: list[str]) -> CheckoutPage:
    """Add products to cart and navigate to Checkout Step One."""
    inventory = InventoryPage(page)
    for product in products:
        inventory.add_to_cart_by_name(product)
    inventory.go_to_cart()

    cart = CartPage(page)
    cart.proceed_to_checkout()
    return CheckoutPage(page)


@allure.feature("Checkout")
@pytest.mark.web
@pytest.mark.regression
class TestCheckout:
    """Order checkout positive and validation tests."""

    @allure.title("Checkout - Complete order end-to-end")
    @pytest.mark.sanity
    @pytest.mark.ci
    def test_complete_checkout_success(self, admin_page):
        product = INVENTORY_DATA["products"]["backpack"]
        customer = INVENTORY_DATA["checkout_customer"]
        expected = INVENTORY_DATA["expected_messages"]

        checkout = _start_checkout(admin_page, [product])
        checkout.fill_customer_info(
            customer["first_name"], customer["last_name"], customer["postal_code"]
        )
        checkout.continue_checkout()
        checkout.finish_checkout()

        assert checkout.get_confirmation_header() == expected["order_complete"]
        assert checkout.get_confirmation_text() == expected["order_complete_text"]

        checkout.back_to_home()
        assert InventoryPage(admin_page).get_cart_count() == 0

    @allure.title("Checkout - Multi-item order summary lists items and accurate totals")
    def test_checkout_order_summary_totals(self, user_page):
        inventory = InventoryPage(user_page)
        products = [
            INVENTORY_DATA["products"]["backpack"],
            INVENTORY_DATA["products"]["bike_light"],
        ]
        names = inventory.get_item_names()
        prices = inventory.get_item_prices()
        expected_subtotal = round(
            sum(prices[names.index(p)] for p in products), 2
        )
        customer = INVENTORY_DATA["checkout_customer"]

        checkout = _start_checkout(user_page, products)
        checkout.fill_customer_info(
            customer["first_name"], customer["last_name"], customer["postal_code"]
        )
        checkout.continue_checkout()

        assert checkout.get_overview_items() == products
        subtotal, tax, total = checkout.get_summary_amounts()
        assert round(subtotal, 2) == expected_subtotal
        assert round(subtotal + tax, 2) == round(total, 2)

    @allure.title("Checkout - Cancel from step one returns user to cart page")
    def test_cancel_checkout_returns_to_cart(self, user_page):
        checkout = _start_checkout(user_page, [INVENTORY_DATA["products"]["backpack"]])
        checkout.cancel_checkout()
        assert "cart.html" in user_page.url

    @allure.title("Checkout - Cancel from overview returns to inventory preserving cart")
    def test_cancel_checkout_overview_preserves_cart(self, user_page):
        customer = INVENTORY_DATA["checkout_customer"]
        checkout = _start_checkout(user_page, [INVENTORY_DATA["products"]["backpack"]])
        checkout.fill_customer_info(
            customer["first_name"], customer["last_name"], customer["postal_code"]
        )
        checkout.continue_checkout()
        checkout.cancel_checkout()

        assert "inventory.html" in user_page.url
        assert InventoryPage(user_page).get_cart_count() == 1

    @allure.title("Checkout - Validation error for {case[description]}")
    @pytest.mark.negative
    @pytest.mark.parametrize(
        "case",
        INVENTORY_DATA["invalid_checkout_cases"],
        ids=lambda c: c["description"],
    )
    def test_checkout_missing_required_fields_shows_error(self, user_page, case):
        checkout = _start_checkout(user_page, [INVENTORY_DATA["products"]["backpack"]])
        checkout.fill_customer_info(
            case["first_name"], case["last_name"], case["postal_code"]
        )
        checkout.continue_checkout()

        assert case["expected_error"] in checkout.get_error_text()

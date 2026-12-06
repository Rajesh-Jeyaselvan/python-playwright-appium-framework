"""Web inventory and cart test suite."""

import allure
import pytest

from common.utils import ConfigLoader
from web.pages.cart_page import CartPage
from web.pages.inventory_page import InventoryPage
from web.pages.login_page import LoginPage

INVENTORY_DATA = ConfigLoader.load_test_data("inventory_data")


@allure.feature("Inventory & Cart")
@pytest.mark.web
@pytest.mark.regression
class TestInventory:
    """Product catalog, sorting, and cart operations."""

    @allure.title("Inventory - Add product to cart updates badge and cart list")
    @pytest.mark.sanity
    @pytest.mark.ci
    def test_add_product_to_cart(self, user_page):
        inventory = InventoryPage(user_page)
        product = INVENTORY_DATA["products"]["backpack"]

        inventory.add_to_cart_by_name(product)
        assert inventory.get_cart_count() == 1

        inventory.go_to_cart()
        cart = CartPage(user_page)
        assert product in cart.get_cart_items()

    @allure.title("Inventory - Remove product from cart clears item")
    def test_remove_product_from_cart(self, user_page):
        inventory = InventoryPage(user_page)
        product = INVENTORY_DATA["products"]["bike_light"]

        inventory.add_to_cart_by_name(product)
        inventory.go_to_cart()

        cart = CartPage(user_page)
        assert product in cart.get_cart_items()
        cart.remove_item(product)
        assert product not in cart.get_cart_items()

    @allure.title("Inventory - Sort products Z to A orders alphabetically descending")
    def test_sort_products_z_to_a(self, user_page):
        inventory = InventoryPage(user_page)
        inventory.sort_by(INVENTORY_DATA["sort_options"]["name_z_to_a"])

        names = inventory.get_item_names()
        assert names == sorted(names, reverse=True)

    @allure.title("Inventory - Sort products by price low to high")
    def test_sort_products_price_low_to_high(self, user_page):
        inventory = InventoryPage(user_page)
        inventory.sort_by(INVENTORY_DATA["sort_options"]["price_low_to_high"])

        prices = inventory.get_item_prices()
        assert prices == sorted(prices)

    @allure.title("Inventory - Add product from detail page and return home")
    def test_add_product_from_detail_page(self, user_page):
        inventory = InventoryPage(user_page)
        product = INVENTORY_DATA["products"]["backpack"]

        inventory.open_product_details(product)
        inventory.add_to_cart_from_details()
        inventory.back_to_products()

        assert inventory.get_cart_count() == 1

    @allure.title("Cart - Continue shopping returns to home preserving cart count")
    def test_continue_shopping_preserves_cart(self, user_page):
        inventory = InventoryPage(user_page)
        inventory.add_to_cart_by_name(INVENTORY_DATA["products"]["backpack"])
        inventory.go_to_cart()

        cart = CartPage(user_page)
        cart.continue_shopping()

        assert inventory.get_title() == INVENTORY_DATA["expected_messages"]["home_title"]
        assert inventory.get_cart_count() == 1

    @allure.title("Menu - Reset App State clears cart badge")
    def test_reset_app_state_clears_cart(self, user_page):
        inventory = InventoryPage(user_page)
        login_page = LoginPage(user_page)

        inventory.add_to_cart_by_name(INVENTORY_DATA["products"]["backpack"])
        assert inventory.get_cart_count() == 1

        login_page.reset_app_state()
        assert inventory.get_cart_count() == 0

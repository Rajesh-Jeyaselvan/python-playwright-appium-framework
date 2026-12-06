"""Web inventory and cart test suite."""

import allure
import pytest

from common.utils import ConfigLoader
from web.pages.cart_page import CartPage
from web.pages.inventory_page import InventoryPage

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

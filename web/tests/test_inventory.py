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

    @allure.title("Inventory - Sort products by name ({sort_key})")
    @pytest.mark.parametrize(
        "sort_key,reverse",
        [("name_a_to_z", False), ("name_z_to_a", True)],
        ids=["A-to-Z", "Z-to-A"],
    )
    def test_sort_products_by_name(self, user_page, sort_key, reverse):
        inventory = InventoryPage(user_page)
        inventory.sort_by(INVENTORY_DATA["sort_options"][sort_key])

        names = inventory.get_item_names()
        assert names == sorted(names, reverse=reverse)

    @allure.title("Inventory - Sort products by price ({sort_key})")
    @pytest.mark.parametrize(
        "sort_key,reverse",
        [("price_low_to_high", False), ("price_high_to_low", True)],
        ids=["low-to-high", "high-to-low"],
    )
    def test_sort_products_by_price(self, user_page, sort_key, reverse):
        inventory = InventoryPage(user_page)
        inventory.sort_by(INVENTORY_DATA["sort_options"][sort_key])

        prices = inventory.get_item_prices()
        assert prices == sorted(prices, reverse=reverse)

    @allure.title("Inventory - Toggle add and remove updates button state and badge")
    def test_toggle_add_and_remove_from_inventory(self, user_page):
        inventory = InventoryPage(user_page)
        backpack = INVENTORY_DATA["products"]["backpack"]
        bike_light = INVENTORY_DATA["products"]["bike_light"]
        labels = INVENTORY_DATA["button_labels"]

        assert inventory.get_item_button_text(backpack) == labels["add_to_cart"]
        inventory.add_to_cart_by_name(backpack)
        inventory.add_to_cart_by_name(bike_light)

        assert inventory.get_item_button_text(backpack) == labels["remove"]
        assert inventory.get_cart_count() == 2

        inventory.remove_from_cart_by_name(backpack)
        assert inventory.get_item_button_text(backpack) == labels["add_to_cart"]
        assert inventory.get_cart_count() == 1

    @allure.title("Inventory - Detail page matches catalog and supports add/remove")
    def test_product_detail_matches_catalog_and_remove(self, user_page):
        inventory = InventoryPage(user_page)
        product = INVENTORY_DATA["products"]["backpack"]

        names = inventory.get_item_names()
        prices = inventory.get_item_prices()
        expected_price = prices[names.index(product)]

        inventory.open_product_details(product)
        detail_name, detail_price = inventory.get_detail_name_and_price()
        assert detail_name == product
        assert detail_price == expected_price

        inventory.add_to_cart_from_details()
        assert inventory.get_cart_count() == 1

        inventory.remove_from_cart_from_details()
        assert inventory.get_cart_count() == 0

        inventory.back_to_products()
        assert inventory.get_title() == INVENTORY_DATA["expected_messages"]["home_title"]

    @allure.title("Cart - Cart items persist across page reload")
    def test_cart_persists_across_page_reload(self, user_page):
        inventory = InventoryPage(user_page)
        products = [
            INVENTORY_DATA["products"]["backpack"],
            INVENTORY_DATA["products"]["bolt_tshirt"],
        ]

        for product in products:
            inventory.add_to_cart_by_name(product)
        assert inventory.get_cart_count() == len(products)

        user_page.reload(wait_until="domcontentloaded")
        assert inventory.get_cart_count() == len(products)

        inventory.go_to_cart()
        cart = CartPage(user_page)
        assert cart.get_cart_items() == products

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

"""Android catalog, sorting, and cart scenarios."""

import allure
import pytest

from common.utils import ConfigLoader
from mobile.common.pages.cart_page import MobileCartPage
from mobile.common.pages.catalog_page import MobileCatalogPage

MOBILE_DATA = ConfigLoader.load_test_data("mobile_data")


@allure.parent_suite("Mobile - Android")
@allure.feature("Android Catalog & Cart")
@pytest.mark.android
@pytest.mark.regression
@pytest.mark.device_type("emulator")
class TestAndroidCatalogAndCart:
    """Android home catalog, sorting, and cart operations."""

    @allure.title("Android - Home catalog screen displays Products title")
    @pytest.mark.sanity
    def test_catalog_home_visible(self, android_driver):
        catalog = MobileCatalogPage(android_driver)
        catalog.dismiss_popups()
        assert catalog.get_title() == MOBILE_DATA["expected"]["android_catalog_title"]

    @allure.title("Android - Sort catalog by name descending and price ascending")
    def test_catalog_sorting(self, android_driver):
        catalog = MobileCatalogPage(android_driver)
        catalog.sort_name_desc()
        catalog.sort_price_asc()
        assert catalog.get_title() == MOBILE_DATA["expected"]["android_catalog_title"]

    @allure.title("Android - Add product to cart and remove it")
    @pytest.mark.sanity
    def test_add_and_remove_from_cart(self, android_driver):
        catalog = MobileCatalogPage(android_driver)
        cart = MobileCartPage(android_driver)

        catalog.open_first_product_and_add_to_cart()
        catalog.go_to_cart()
        assert cart.is_cart_displayed()

        cart.remove_item()
        assert cart.is_cart_empty()

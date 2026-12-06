"""iOS catalog, sorting, and cart scenarios."""

import allure
import pytest

from common.utils import ConfigLoader
from mobile.common.pages.cart_page import MobileCartPage
from mobile.common.pages.catalog_page import MobileCatalogPage

MOBILE_DATA = ConfigLoader.load_test_data("mobile_data")


@allure.parent_suite("Mobile - iOS")
@allure.feature("iOS Catalog & Cart")
@pytest.mark.ios
@pytest.mark.regression
@pytest.mark.device_type("simulator")
class TestIOSCatalogAndCart:
    """iOS home catalog, sorting, and cart operations."""

    @allure.title("iOS - Home catalog screen displays Products title")
    @pytest.mark.sanity
    def test_catalog_home_visible(self, ios_driver):
        catalog = MobileCatalogPage(ios_driver)
        catalog.dismiss_popups()
        assert catalog.get_title() == MOBILE_DATA["expected"]["ios_catalog_title"]

    @allure.title("iOS - Sort catalog by name descending and price ascending")
    def test_catalog_sorting(self, ios_driver):
        catalog = MobileCatalogPage(ios_driver)
        catalog.sort_name_desc()
        catalog.sort_price_asc()
        assert catalog.get_title() == MOBILE_DATA["expected"]["ios_catalog_title"]

    @allure.title("iOS - Add product to cart and remove it")
    @pytest.mark.sanity
    def test_add_and_remove_from_cart(self, ios_driver):
        catalog = MobileCatalogPage(ios_driver)
        cart = MobileCartPage(ios_driver)

        catalog.open_first_product_and_add_to_cart()
        catalog.go_to_cart()
        assert cart.is_cart_displayed()

        cart.remove_item()
        assert cart.is_cart_empty()

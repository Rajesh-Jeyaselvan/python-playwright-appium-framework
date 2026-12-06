"""Android end-to-end smoke flow: Login -> Catalog -> Cart -> Order -> Logout."""

import allure
import pytest

from common.utils import ConfigLoader
from mobile.common.pages.cart_page import MobileCartPage
from mobile.common.pages.catalog_page import MobileCatalogPage
from mobile.common.pages.checkout_page import MobileCheckoutPage
from mobile.common.pages.login_page import MobileLoginPage

MOBILE_DATA = ConfigLoader.load_test_data("mobile_data")


@allure.parent_suite("Mobile - Android")
@allure.feature("Android End-to-End Smoke")
@allure.severity(allure.severity_level.BLOCKER)
@pytest.mark.android
@pytest.mark.sanity
@pytest.mark.device_type("emulator")
class TestAndroidSmokeE2E:
    """Full Android purchase and logout smoke journey."""

    @allure.title("Android Smoke E2E - Login, add to cart, place order, and logout")
    def test_android_complete_purchase_and_logout(self, android_driver):
        login_page = MobileLoginPage(android_driver)
        catalog = MobileCatalogPage(android_driver)
        cart = MobileCartPage(android_driver)
        checkout = MobileCheckoutPage(android_driver)

        shipping = MOBILE_DATA["shipping"]
        payment = MOBILE_DATA["payment"]

        with allure.step("1. Dismiss popups and log in"):
            login_page.dismiss_popups()
            login_page.open_login_from_menu()
            login_page.login("StandardUser")

        with allure.step("2. Verify catalog home and add product to cart"):
            assert catalog.get_title() == MOBILE_DATA["expected"]["android_catalog_title"]
            catalog.open_first_product_and_add_to_cart()
            catalog.go_to_cart()
            assert cart.is_cart_displayed()

        with allure.step("3. Complete shipping, payment, and place order"):
            cart.proceed_to_checkout()
            checkout.fill_shipping(
                shipping["full_name"],
                shipping["address"],
                shipping["city"],
                shipping["zip_code"],
                shipping["country"],
            )
            checkout.fill_payment_and_review(
                payment["card_name"],
                payment["card_number"],
                payment["expiry"],
                payment["cvv"],
            )
            checkout.place_order()
            assert (
                checkout.get_confirmation_title()
                == MOBILE_DATA["expected"]["android_checkout_complete"]
            )

        with allure.step("4. Continue shopping and log out"):
            checkout.continue_shopping()
            login_page.logout()

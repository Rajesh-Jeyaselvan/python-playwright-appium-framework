"""Shared mobile checkout page object for Android and iOS."""

import allure

from mobile.common.pages.base_page import UnifiedMobilePage


class MobileCheckoutPage(UnifiedMobilePage):
    """Cross-platform shipping, payment, and order confirmation page."""

    android_prefix = "AndroidCheckout"
    ios_prefix = "IosCheckout"

    @allure.step("Fill shipping details")
    def fill_shipping(
        self, full_name: str, address: str, city: str, zip_code: str, country: str
    ) -> None:
        """Fill shipping form and proceed to payment."""
        self.utils.type_text(self.loc("inputFullName"), full_name)
        self.utils.type_text(self.loc("inputAddress"), address)
        self.utils.type_text(self.loc("inputCity"), city)
        self.utils.type_text(self.loc("inputZip"), zip_code)
        self.utils.type_text(self.loc("inputCountry"), country)
        self.utils.hide_keyboard()
        self.utils.tap(self.loc("btnToPayment"))

    @allure.step("Fill payment details and review order")
    def fill_payment_and_review(
        self, card_name: str, card_number: str, expiry: str, cvv: str
    ) -> None:
        """Fill payment card details and tap Review Order."""
        self.utils.type_text(self.loc("inputCardName"), card_name)
        self.utils.type_text(self.loc("inputCardNumber"), card_number)
        self.utils.type_text(self.loc("inputExpiry"), expiry)
        self.utils.type_text(self.loc("inputCvv"), cvv, mask_log=True)
        self.utils.hide_keyboard()
        self.utils.tap(self.loc("btnReviewOrder"))

    @allure.step("Place mobile order")
    def place_order(self) -> None:
        """Tap Place Order button."""
        self.utils.tap(self.loc("btnPlaceOrder"))

    def get_confirmation_title(self) -> str:
        """Return order confirmation title text."""
        return self.utils.get_text(self.loc("confirmationTitle"))

    @allure.step("Continue shopping after checkout")
    def continue_shopping(self) -> None:
        """Tap Continue Shopping button."""
        self.utils.tap(self.loc("btnContinueShopping"))

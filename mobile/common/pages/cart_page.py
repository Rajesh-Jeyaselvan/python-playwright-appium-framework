"""Shared mobile cart page object for Android and iOS."""

import allure

from mobile.common.pages.base_page import UnifiedMobilePage


class MobileCartPage(UnifiedMobilePage):
    """Cross-platform shopping cart page."""

    android_prefix = "AndroidCart"
    ios_prefix = "IosCart"

    def is_cart_displayed(self) -> bool:
        """Verify cart screen is visible."""
        return self.utils.is_visible(self.loc("cartTitle"))

    @allure.step("Remove item from mobile cart")
    def remove_item(self) -> None:
        """Remove item from cart."""
        self.utils.tap(self.loc("btnRemoveItem"))

    def is_cart_empty(self) -> bool:
        """Check whether empty cart message is displayed."""
        return self.utils.is_visible(self.loc("emptyCartTitle"))

    @allure.step("Proceed to mobile checkout")
    def proceed_to_checkout(self) -> None:
        """Tap Proceed To Checkout."""
        self.utils.tap(self.loc("btnProceedToCheckout"))

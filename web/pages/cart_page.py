"""Shopping cart page object."""

import allure

from web.pages.base_page import BasePage


class CartPage(BasePage):
    """Page object for reviewing and updating cart items."""

    S = "WebCart"

    def get_cart_items(self) -> list[str]:
        """Return product names currently in the cart."""
        return self.utils.get_all_texts(self.loc(self.S, "cartItemName"))

    def get_cart_item_prices(self) -> list[float]:
        """Return prices of products currently in the cart."""
        return [
            float(text.lstrip("$"))
            for text in self.utils.get_all_texts(self.loc(self.S, "cartItemPrice"))
        ]

    def get_cart_item_count(self) -> int:
        """Return number of line items in the cart."""
        return self.utils.get_count(self.loc(self.S, "cartItems"))

    @allure.step("Remove '{item_name}' from cart")
    def remove_item(self, item_name: str) -> None:
        """Remove a specific item from the cart."""
        btn = self.loc(self.S, "removeButtonTemplate", item_name=item_name)
        self.utils.click(btn)

    @allure.step("Proceed to checkout")
    def proceed_to_checkout(self) -> None:
        """Click Checkout button."""
        self.utils.click(self.loc(self.S, "btnCheckout"))

    @allure.step("Continue shopping from cart")
    def continue_shopping(self) -> None:
        """Click Continue Shopping button."""
        self.utils.click(self.loc(self.S, "btnContinueShopping"))

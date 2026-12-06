"""Shopping cart page object."""

from web.pages.base_page import BasePage


class CartPage(BasePage):
    """Page object for reviewing and updating cart items."""

    S = "WebCart"

    def get_cart_items(self) -> list[str]:
        """Return product names currently in the cart."""
        return [
            el.inner_text().strip()
            for el in self.page.locator(self.loc(self.S, "cartItemName")).all()
        ]

    def remove_item(self, item_name: str) -> None:
        """Remove a specific item from the cart."""
        btn = self.loc(self.S, "removeButtonTemplate", item_name=item_name)
        self.utils.click(btn)

    def proceed_to_checkout(self) -> None:
        """Click Checkout button."""
        self.utils.click(self.loc(self.S, "btnCheckout"))

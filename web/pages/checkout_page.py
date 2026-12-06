"""Checkout information and confirmation page object."""

from web.pages.base_page import BasePage


class CheckoutPage(BasePage):
    """Page object for checkout step one, overview, and completion."""

    S = "WebCheckout"

    def fill_customer_info(
        self, first_name: str, last_name: str, postal_code: str
    ) -> None:
        """Fill customer shipping details."""
        if first_name:
            self.utils.fill(self.loc(self.S, "inputFirstName"), first_name)
        if last_name:
            self.utils.fill(self.loc(self.S, "inputLastName"), last_name)
        if postal_code:
            self.utils.fill(self.loc(self.S, "inputPostalCode"), postal_code)

    def continue_checkout(self) -> None:
        """Submit customer details to proceed to overview."""
        self.utils.click(self.loc(self.S, "btnContinue"))

    def finish_checkout(self) -> None:
        """Complete the order."""
        self.utils.click(self.loc(self.S, "btnFinish"))

    def get_confirmation_header(self) -> str:
        """Return order confirmation header text."""
        return self.utils.get_text(self.loc(self.S, "confirmationHeader"))

    def get_error_text(self) -> str:
        """Return checkout validation error text."""
        return self.utils.get_text(self.loc(self.S, "errorText"))

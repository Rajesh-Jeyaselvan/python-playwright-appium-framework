"""Checkout information and confirmation page object."""

import allure

from web.pages.base_page import BasePage


class CheckoutPage(BasePage):
    """Page object for checkout step one, overview, and completion."""

    S = "WebCheckout"

    @allure.step("Fill checkout customer info: {first_name} {last_name}")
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

    @allure.step("Continue checkout to overview")
    def continue_checkout(self) -> None:
        """Submit customer details to proceed to overview."""
        self.utils.click(self.loc(self.S, "btnContinue"))

    @allure.step("Cancel checkout")
    def cancel_checkout(self) -> None:
        """Click Cancel on checkout page."""
        self.utils.click(self.loc(self.S, "btnCancel"))

    @allure.step("Finish order")
    def finish_checkout(self) -> None:
        """Complete the order."""
        self.utils.click(self.loc(self.S, "btnFinish"))

    def get_overview_items(self) -> list[str]:
        """Return product names listed in checkout overview."""
        return self.utils.get_all_texts(self.loc(self.S, "overviewItemName"))

    def get_summary_amounts(self) -> tuple[float, float, float]:
        """Return (subtotal, tax, total) floats from checkout overview."""
        subtotal = float(self.utils.get_text(self.loc(self.S, "summarySubtotal")).split("$")[-1])
        tax = float(self.utils.get_text(self.loc(self.S, "summaryTax")).split("$")[-1])
        total = float(self.utils.get_text(self.loc(self.S, "summaryTotal")).split("$")[-1])
        return subtotal, tax, total

    @allure.step("Return to home products page")
    def back_to_home(self) -> None:
        """Click Back Home after order completion."""
        self.utils.click(self.loc(self.S, "btnBackHome"))

    def get_confirmation_header(self) -> str:
        """Return order confirmation header text."""
        return self.utils.get_text(self.loc(self.S, "confirmationHeader"))

    def get_confirmation_text(self) -> str:
        """Return order confirmation description text."""
        return self.utils.get_text(self.loc(self.S, "confirmationText"))

    def get_error_text(self) -> str:
        """Return checkout validation error text."""
        return self.utils.get_text(self.loc(self.S, "errorText"))

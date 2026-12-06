"""Inventory / product catalog page object."""

import allure

from web.pages.base_page import BasePage


class InventoryPage(BasePage):
    """Page object for product listing, sorting, and cart navigation."""

    S = "WebInventory"

    def get_title(self) -> str:
        """Return inventory page header text."""
        return self.utils.get_text(self.loc(self.S, "titleHeader"))

    def get_item_names(self) -> list[str]:
        """Return all visible product names in display order."""
        return [
            el.inner_text().strip()
            for el in self.page.locator(self.loc(self.S, "itemName")).all()
        ]

    def get_item_prices(self) -> list[float]:
        """Return all visible product prices as floats in display order."""
        return [
            float(el.inner_text().strip().lstrip("$"))
            for el in self.page.locator(self.loc(self.S, "itemPrice")).all()
        ]

    @allure.step("Open product details for '{item_name}'")
    def open_product_details(self, item_name: str) -> None:
        """Click a product title to open its detail page."""
        self.utils.click(self.loc(self.S, "itemNameLinkTemplate", item_name=item_name))

    @allure.step("Add product to cart from detail page")
    def add_to_cart_from_details(self) -> None:
        """Click Add to cart on the product detail page."""
        self.utils.click(self.loc(self.S, "detailAddToCart"))

    @allure.step("Navigate back to products listing")
    def back_to_products(self) -> None:
        """Click Back to products on the detail page."""
        self.utils.click(self.loc(self.S, "detailBackToProducts"))

    @allure.step("Add '{item_name}' to cart")
    def add_to_cart_by_name(self, item_name: str) -> None:
        """Click Add to cart for a specific product name."""
        btn = self.loc(self.S, "addToCartButtonTemplate", item_name=item_name)
        self.utils.click(btn)

    def get_cart_count(self) -> int:
        """Return current cart badge count, or 0 if badge is hidden."""
        badge = self.loc(self.S, "cartBadge")
        if not self.utils.is_visible(badge, timeout_ms=2000):
            return 0
        return int(self.utils.get_text(badge))

    @allure.step("Sort inventory by '{option_value}'")
    def sort_by(self, option_value: str) -> None:
        """Sort inventory items using dropdown option value."""
        self.utils.select_option(self.loc(self.S, "sortDropdown"), option_value)

    @allure.step("Navigate to shopping cart")
    def go_to_cart(self) -> None:
        """Open shopping cart page."""
        self.utils.click(self.loc(self.S, "cartLink"))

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
        return self.utils.get_all_texts(self.loc(self.S, "itemName"))

    def get_item_prices(self) -> list[float]:
        """Return all visible product prices as floats in display order."""
        return [
            float(text.lstrip("$"))
            for text in self.utils.get_all_texts(self.loc(self.S, "itemPrice"))
        ]

    @allure.step("Open product details for '{item_name}'")
    def open_product_details(self, item_name: str) -> None:
        """Click a product title to open its detail page."""
        self.utils.click(self.loc(self.S, "itemNameLinkTemplate", item_name=item_name))

    def get_detail_name_and_price(self) -> tuple[str, float]:
        """Return (name, price) displayed on the product detail page."""
        name = self.utils.get_text(self.loc(self.S, "itemName"))
        price = float(self.utils.get_text(self.loc(self.S, "itemPrice")).lstrip("$"))
        return name, price

    @allure.step("Add product to cart from detail page")
    def add_to_cart_from_details(self) -> None:
        """Click Add to cart on the product detail page."""
        self.utils.click(self.loc(self.S, "detailAddToCart"))

    @allure.step("Remove product from cart on detail page")
    def remove_from_cart_from_details(self) -> None:
        """Click Remove on the product detail page."""
        self.utils.click(self.loc(self.S, "detailRemove"))

    @allure.step("Navigate back to products listing")
    def back_to_products(self) -> None:
        """Click Back to products on the detail page."""
        self.utils.click(self.loc(self.S, "detailBackToProducts"))

    @allure.step("Add '{item_name}' to cart")
    def add_to_cart_by_name(self, item_name: str) -> None:
        """Click Add to cart for a specific product name."""
        btn = self.loc(self.S, "addToCartButtonTemplate", item_name=item_name)
        self.utils.click(btn)

    @allure.step("Remove '{item_name}' from cart on inventory page")
    def remove_from_cart_by_name(self, item_name: str) -> None:
        """Click Remove for a specific product name on the inventory page."""
        btn = self.loc(self.S, "addToCartButtonTemplate", item_name=item_name)
        self.utils.click(btn)

    def get_item_button_text(self, item_name: str) -> str:
        """Return the action button label ('Add to cart' or 'Remove') for an item."""
        btn = self.loc(self.S, "addToCartButtonTemplate", item_name=item_name)
        return self.utils.get_text(btn)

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

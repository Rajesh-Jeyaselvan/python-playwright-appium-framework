"""Shared mobile catalog / home screen page object for Android and iOS."""

import allure

from mobile.common.pages.base_page import UnifiedMobilePage


class MobileCatalogPage(UnifiedMobilePage):
    """Cross-platform catalog, sorting, and product selection page."""

    android_prefix = "AndroidCatalog"
    ios_prefix = "IosCatalog"

    def get_title(self) -> str:
        """Return catalog header text."""
        return self.utils.get_text(self.loc("productsTitle"))

    @allure.step("Sort mobile catalog descending by name")
    def sort_name_desc(self) -> None:
        """Open sort menu and select Name - Descending."""
        self.utils.tap(self.loc("sortButton"))
        self.utils.tap(self.loc("sortNameDesc"))

    @allure.step("Sort mobile catalog ascending by price")
    def sort_price_asc(self) -> None:
        """Open sort menu and select Price - Ascending."""
        self.utils.tap(self.loc("sortButton"))
        self.utils.tap(self.loc("sortPriceAsc"))

    @allure.step("Open first product and add to cart")
    def open_first_product_and_add_to_cart(self) -> None:
        """Select first catalog item and tap Add to Cart."""
        self.utils.tap(self.loc("firstProductTitle"))
        self.utils.tap(self.loc("btnAddToCart"))

    @allure.step("Open mobile shopping cart")
    def go_to_cart(self) -> None:
        """Tap cart icon."""
        self.utils.tap(self.loc("cartIcon"))

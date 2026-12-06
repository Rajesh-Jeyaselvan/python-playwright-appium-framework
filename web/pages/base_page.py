"""BasePage shared by all web page objects."""

from playwright.sync_api import Page

from common.utils import ConfigLoader, WebUtils


class BasePage:
    """Base page providing WebUtils and YAML locator lookup."""

    def __init__(self, page: Page) -> None:
        self.page = page
        self.utils = WebUtils(page)
        self.locators = ConfigLoader.load_locators()

    def loc(self, section: str, key: str, **format_args: str) -> str:
        """Resolve a locator string from configs/locators/*.yaml."""
        selector = self.locators[section][key]
        if format_args:
            return selector.format(**format_args)
        return selector

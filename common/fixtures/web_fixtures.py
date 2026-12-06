"""Playwright browser, context, page, and pre-authenticated role fixtures."""

from typing import Generator

import pytest
from playwright.sync_api import Browser, BrowserContext, Page, sync_playwright

from common.config_manager import ConfigManager


@pytest.fixture(scope="session")
def browser() -> Generator[Browser, None, None]:
    """Launch Playwright browser once per test session."""
    browser_cfg = ConfigManager.get_browser_config()
    browser_type_name = browser_cfg.get("type", "chromium").lower()
    headless = bool(browser_cfg.get("headless", False))

    with sync_playwright() as p:
        launcher = getattr(p, browser_type_name)
        browser_instance = launcher.launch(headless=headless)
        yield browser_instance
        browser_instance.close()


def _new_context(browser: Browser) -> BrowserContext:
    """Create a browser context configured with viewport and default timeouts."""
    viewport = ConfigManager.get_browser_config().get(
        "viewport", {"width": 1920, "height": 1080}
    )
    timeout_ms = int(ConfigManager.get_waits_config().get("default_timeout", 30)) * 1000
    ctx = browser.new_context(viewport=viewport)
    ctx.set_default_timeout(timeout_ms)
    ctx.set_default_navigation_timeout(timeout_ms)
    return ctx


@pytest.fixture(scope="function")
def context(browser: Browser) -> Generator[BrowserContext, None, None]:
    """Create a fresh isolated browser context per test."""
    ctx = _new_context(browser)
    yield ctx
    ctx.close()


@pytest.fixture(scope="function")
def page(context: BrowserContext) -> Generator[Page, None, None]:
    """Provide a clean Playwright page per test."""
    pg = context.new_page()
    yield pg
    pg.close()


def _create_logged_in_page(browser: Browser, account_name: str) -> Generator[Page, None, None]:
    from web.pages.login_page import LoginPage

    ctx = _new_context(browser)
    pg = ctx.new_page()
    login_page = LoginPage(pg)
    login_page.open()
    login_page.login(account_name)
    yield pg
    pg.close()
    ctx.close()


@pytest.fixture(scope="function")
def user_page(browser: Browser) -> Generator[Page, None, None]:
    """Provide a page already logged in as StandardUser."""
    yield from _create_logged_in_page(browser, "StandardUser")


@pytest.fixture(scope="function")
def admin_page(browser: Browser) -> Generator[Page, None, None]:
    """Provide a page already logged in as AdminUser."""
    yield from _create_logged_in_page(browser, "AdminUser")

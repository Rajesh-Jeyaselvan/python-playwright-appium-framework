"""Web test fixtures and Allure journey-ordering hook."""

from pathlib import Path

import allure
import pytest

from common.fixtures.web_fixtures import admin_page, browser, context, page, user_page
from common.utils import ConfigLoader

__all__ = ["browser", "context", "page", "user_page", "admin_page"]


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    """Order web tests and assign Allure suites from configs/report_structure.yaml."""
    structure = ConfigLoader.load_report_structure()
    steps = structure.get("steps", [])
    other_label = structure.get("other", "99 Other")

    file_order: dict[str, tuple[int, str, str]] = {}
    for idx, step in enumerate(steps):
        step_name = step["name"]
        for file_stem, suite_label in step.get("files", {}).items():
            file_order[file_stem] = (idx, step_name, suite_label)

    def sort_key(item: pytest.Item) -> tuple[int, str]:
        stem = Path(str(item.fspath)).stem
        if stem in file_order:
            order_idx, step_name, suite_label = file_order[stem]
        else:
            order_idx, step_name, suite_label = (len(steps), other_label, stem)

        item.add_marker(allure.parent_suite("Web UI"), append=False)
        item.add_marker(allure.suite(step_name), append=False)
        item.add_marker(allure.sub_suite(suite_label), append=False)
        return (order_idx, item.nodeid)

    items.sort(key=sort_key)

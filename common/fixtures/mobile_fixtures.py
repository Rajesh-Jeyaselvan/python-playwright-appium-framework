"""Class-scoped Appium driver fixtures for Android and iOS."""

from typing import Any, Generator

import pytest

from mobile.android.helpers.driver import AndroidDriver
from mobile.ios.helpers.driver import IOSDriver


def _resolve_device_type(request: pytest.FixtureRequest, default: str) -> str:
    marker = request.node.get_closest_marker("device_type")
    if marker and marker.args:
        return str(marker.args[0])
    return default


@pytest.fixture(scope="class")
def android_driver(request: pytest.FixtureRequest) -> Generator[Any, None, None]:
    """Start one Android Appium session per test class."""
    device_type = _resolve_device_type(request, "emulator")
    driver_helper = AndroidDriver(device_type=device_type)
    driver = driver_helper.start()
    yield driver
    driver_helper.stop()


@pytest.fixture(scope="class")
def ios_driver(request: pytest.FixtureRequest) -> Generator[Any, None, None]:
    """Start one iOS Appium session per test class."""
    device_type = _resolve_device_type(request, "simulator")
    driver_helper = IOSDriver(device_type=device_type)
    driver = driver_helper.start()
    yield driver
    driver_helper.stop()

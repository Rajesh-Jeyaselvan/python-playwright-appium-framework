"""Session-scoped API client and auth token fixtures."""

from typing import Generator

import pytest

from common.config_manager import ConfigManager
from common.utils import APIUtils


@pytest.fixture(scope="session")
def api_base_url() -> str:
    """Return active environment API base URL."""
    return ConfigManager.get_api_base_url()


@pytest.fixture(scope="session")
def api_client(api_base_url: str) -> Generator[APIUtils, None, None]:
    """Provide a shared APIUtils session."""
    client = APIUtils(base_url=api_base_url)
    yield client
    client.session.close()


@pytest.fixture(scope="session")
def auth_token(api_client: APIUtils) -> str:
    """Authenticate against /auth and return a session token."""
    creds = ConfigManager.get_credentials("ApiAdmin")
    resp = api_client.post(
        "/auth",
        json={"username": creds["username"], "password": creds["password"]},
    )
    assert resp.status_code == 200, f"Auth failed: {resp.text}"
    token = resp.json().get("token")
    assert token, f"Auth token missing in response: {resp.text}"
    api_client.set_auth_cookie(token)
    return token

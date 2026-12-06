"""Environment-aware configuration manager with YAML caching and .env overrides."""

import os
from pathlib import Path
from typing import Any

import yaml
from dotenv import load_dotenv

load_dotenv()

CONFIG_PATH = Path("configs/config.yaml")
DEVICE_CONFIG_PATH = Path("configs/device_config.yaml")


class ConfigManager:
    """Loads and caches config.yaml and device_config.yaml."""

    _config_cache: dict[str, Any] | None = None
    _device_config_cache: dict[str, Any] | None = None

    @classmethod
    def _load_main_config(cls) -> dict[str, Any]:
        if cls._config_cache is None:
            with CONFIG_PATH.open("r", encoding="utf-8") as f:
                cls._config_cache = yaml.safe_load(f) or {}
        return cls._config_cache

    @classmethod
    def _load_device_config(cls) -> dict[str, Any]:
        if cls._device_config_cache is None:
            with DEVICE_CONFIG_PATH.open("r", encoding="utf-8") as f:
                cls._device_config_cache = yaml.safe_load(f) or {}
        return cls._device_config_cache

    @classmethod
    def get_environment(cls) -> str:
        """Return active environment name from TEST_ENV (default: QA)."""
        return os.getenv("TEST_ENV", "QA").strip().upper()

    @classmethod
    def get_environment_config(cls) -> dict[str, Any]:
        """Return the ENV_<NAME> block from config.yaml."""
        cfg = cls._load_main_config()
        env_key = f"ENV_{cls.get_environment()}"
        if env_key not in cfg:
            raise KeyError(f"Environment '{env_key}' not found in {CONFIG_PATH}")
        return cfg[env_key]

    @classmethod
    def get_url(cls, site_key: str = "base_url", layer: str = "web") -> str:
        """Return URL for the active environment and layer."""
        env_cfg = cls.get_environment_config()
        return env_cfg[layer][site_key]

    @classmethod
    def get_api_base_url(cls) -> str:
        """Return API base URL for the active environment."""
        return cls.get_url("base_url", layer="api")

    @classmethod
    def get_credentials(cls, account_name: str) -> dict[str, str]:
        """Return credentials for an account, allowing .env variable overrides."""
        env_cfg = cls.get_environment_config()
        creds = dict(env_cfg.get("credentials", {}).get(account_name, {}))
        if not creds:
            raise KeyError(
                f"Account '{account_name}' not configured for {cls.get_environment()}"
            )

        user_env = creds.get("username_env")
        pass_env = creds.get("password_env")
        if user_env and os.getenv(user_env):
            creds["username"] = os.getenv(user_env, "")
        if pass_env and os.getenv(pass_env):
            creds["password"] = os.getenv(pass_env, "")
        return creds

    @classmethod
    def get_browser_config(cls) -> dict[str, Any]:
        """Return browser configuration, forcing headless=True when CI is set."""
        cfg = cls._load_main_config()
        browser = dict(cfg.get("browser", {}))
        if os.getenv("CI", "").lower() in ("1", "true", "yes"):
            browser["headless"] = True
        return browser

    @classmethod
    def get_waits_config(cls) -> dict[str, Any]:
        """Return timeout settings."""
        cfg = cls._load_main_config()
        return dict(cfg.get("waits", {"default_timeout": 30}))

    @classmethod
    def get_device_config(cls, platform: str, device_type: str) -> dict[str, Any]:
        """Return Appium capabilities for platform ('android'|'ios') and device_type."""
        cfg = cls._load_device_config()
        platform_cfg = cfg.get(platform.lower(), {})
        if device_type not in platform_cfg:
            raise KeyError(
                f"Device profile '{device_type}' not found under '{platform}' in {DEVICE_CONFIG_PATH}"
            )
        return dict(platform_cfg[device_type])

    @classmethod
    def get_appium_server_url(cls) -> str:
        """Return Appium server URL."""
        cfg = cls._load_device_config()
        return cfg.get("appium_server_url", "http://127.0.0.1:4723")

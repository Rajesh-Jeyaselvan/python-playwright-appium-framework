#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

eval "$(python3 -c '
from common.config_manager import ConfigManager
std = ConfigManager.get_credentials("StandardUser")
print(f"export MAESTRO_USER=\"{std[\"username\"]}\"")
print(f"export MAESTRO_PASS=\"{std[\"password\"]}\"")
' )"

maestro test \
  -e USERNAME="${MAESTRO_USER}" \
  -e PASSWORD="${MAESTRO_PASS}" \
  "${SCRIPT_DIR}/tests/"

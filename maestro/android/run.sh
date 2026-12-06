#!/usr/bin/env bash
set -euo pipefail

SUITE="${1:-all}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/../.." && pwd)"
REPORT_DIR="${SCRIPT_DIR}/reports"
mkdir -p "${REPORT_DIR}"

# Load credentials from configs/config.yaml without hardcoding secrets
eval "$(python3 -c '
from common.config_manager import ConfigManager
std = ConfigManager.get_credentials("StandardUser")
bad = ConfigManager.get_credentials("WrongPassword")
print(f"export MAESTRO_USER=\"{std[\"username\"]}\"")
print(f"export MAESTRO_PASS=\"{std[\"password\"]}\"")
print(f"export MAESTRO_BAD_PASS=\"{bad[\"password\"]}\"")
' )"

run_gate() {
  echo "[Maestro Gate] Running login verification first..."
  maestro test \
    -e USERNAME="${MAESTRO_USER}" \
    -e PASSWORD="${MAESTRO_PASS}" \
    "${SCRIPT_DIR}/tests/login_valid_admin_email.yaml"
}

case "${SUITE}" in
  login)
    run_gate
    ;;
  negative)
    maestro test \
      -e USERNAME="${MAESTRO_USER}" \
      -e BAD_PASSWORD="${MAESTRO_BAD_PASS}" \
      "${SCRIPT_DIR}/tests/login_invalid_wrong_password.yaml"
    ;;
  all)
    run_gate
    maestro test \
      -e USERNAME="${MAESTRO_USER}" \
      -e BAD_PASSWORD="${MAESTRO_BAD_PASS}" \
      "${SCRIPT_DIR}/tests/"
    ;;
  *)
    echo "Usage: $0 {login|negative|all}"
    exit 1
    ;;
esac

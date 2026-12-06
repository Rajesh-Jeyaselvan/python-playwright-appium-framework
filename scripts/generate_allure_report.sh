#!/usr/bin/env bash
set -euo pipefail

if ! command -v allure >/dev/null 2>&1; then
  echo "Allure CLI not found in PATH. Install it (e.g. 'brew install allure') first." >&2
  exit 1
fi

if [ ! -d "reports/allure-results" ]; then
  echo "No reports/allure-results directory found. Run pytest first." >&2
  exit 1
fi

allure generate reports/allure-results -o reports/allure-report --clean
echo "Allure HTML report generated at reports/allure-report/index.html"

if [ "${1:-}" = "--open" ]; then
  allure open reports/allure-report
fi

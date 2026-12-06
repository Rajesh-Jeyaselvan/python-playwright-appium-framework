param(
    [switch]$Open
)

$ErrorActionPreference = "Stop"

if (-not (Get-Command allure -ErrorAction SilentlyContinue)) {
    Write-Error "Allure CLI not found in PATH. Install via Scoop/Chocolatey or download from https://github.com/allure-framework/allure2/releases"
    exit 1
}

if (-not (Test-Path "reports/allure-results")) {
    Write-Error "No reports/allure-results directory found. Run pytest first."
    exit 1
}

allure generate reports/allure-results -o reports/allure-report --clean
Write-Host "Allure HTML report generated at reports/allure-report/index.html"

if ($Open) {
    allure open reports/allure-report
}

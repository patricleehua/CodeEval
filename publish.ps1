<#
.SYNOPSIS
    Build and publish code-eval to PyPI.

.DESCRIPTION
    Automates: clean dist → uv build → uv publish.
    Token is resolved in order:
      1. -Token parameter
      2. $env:UV_PUBLISH_TOKEN environment variable
      3. .pypi-token file in project root (one line, token only)

.EXAMPLE
    .\publish.ps1                  # use env var or .pypi-token file
    .\publish.ps1 -Token pypi-xxx  # pass token directly
#>

param(
    [string]$Token
)

$ErrorActionPreference = "Stop"

# --- Resolve token -----------------------------------------------------------
if (-not $Token) {
    $Token = $env:UV_PUBLISH_TOKEN
}

if (-not $Token) {
    $tokenFile = Join-Path $PSScriptRoot ".pypi-token"
    if (Test-Path $tokenFile) {
        $Token = (Get-Content $tokenFile -Raw).Trim()
        Write-Host "[*] Token loaded from .pypi-token" -ForegroundColor DarkGray
    }
}

if (-not $Token) {
    Write-Host "[!] No PyPI token found." -ForegroundColor Red
    Write-Host "    Provide it via one of:" -ForegroundColor Yellow
    Write-Host "      1. .\publish.ps1 -Token <your-token>"
    Write-Host "      2. `$env:UV_PUBLISH_TOKEN = '<your-token>'"
    Write-Host "      3. Save token to .pypi-token file in project root"
    exit 1
}

# --- Clean dist --------------------------------------------------------------
$distDir = Join-Path $PSScriptRoot "dist"
if (Test-Path $distDir) {
    Remove-Item "$distDir\*" -Recurse -Force
    Write-Host "[1/3] Cleaned dist/" -ForegroundColor Cyan
} else {
    New-Item -ItemType Directory -Path $distDir | Out-Null
    Write-Host "[1/3] Created dist/" -ForegroundColor Cyan
}

# --- Build -------------------------------------------------------------------
Write-Host "[2/3] Building..." -ForegroundColor Cyan
uv build
if ($LASTEXITCODE -ne 0) {
    Write-Host "[!] Build failed." -ForegroundColor Red
    exit 1
}

# --- Publish -----------------------------------------------------------------
Write-Host "[3/3] Publishing to PyPI..." -ForegroundColor Cyan
uv publish --token $Token
if ($LASTEXITCODE -ne 0) {
    Write-Host "[!] Publish failed." -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "[OK] Published successfully!" -ForegroundColor Green

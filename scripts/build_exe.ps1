$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location $Root
if (-not (Test-Path ".\.venv\Scripts\python.exe")) {
  python -m venv .venv
}
.\.venv\Scripts\python.exe -m pip install --upgrade pip pyinstaller
.\.venv\Scripts\pyinstaller.exe --noconfirm --clean --onefile --name SantoraOmniLauncher launcher.py
Copy-Item ".\dist\SantoraOmniLauncher.exe" ".\SantoraOmniLauncher.exe" -Force
Write-Host "Built SantoraOmniLauncher.exe"

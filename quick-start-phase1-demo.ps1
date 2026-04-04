$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$frontendScript = Join-Path $root "quick-start-frontend.ps1"
$backendScript = "/mnt/c/Users/Aaron/Desktop/proj/scripts/wsl/run_assistant_gateway.sh"
$url = "http://localhost:5173"

if (-not (Test-Path $frontendScript)) {
    throw "Frontend script not found at $frontendScript"
}

if (-not (Get-Command wsl -ErrorAction SilentlyContinue)) {
    throw "WSL is required but was not found on PATH."
}

$backendCommand = "wsl bash -lc 'bash $backendScript'"
$frontendCommand = "& `"$frontendScript`""

Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-ExecutionPolicy", "Bypass",
    "-Command", $backendCommand
)

Start-Sleep -Seconds 3

Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-ExecutionPolicy", "Bypass",
    "-Command", $frontendCommand
)

Start-Sleep -Seconds 6
Start-Process $url

Write-Host "Phase 1 demo launch started."
Write-Host "Backend: http://localhost:8000"
Write-Host "Frontend: $url"

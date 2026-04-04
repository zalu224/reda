$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$frontend = Join-Path $root "frontend"
$startScript = Join-Path $root "quick-start-frontend.ps1"
$url = "http://localhost:5173"

if (-not (Test-Path $startScript)) {
    throw "Frontend start script not found at $startScript"
}

if (-not (Get-Command powershell -ErrorAction SilentlyContinue)) {
    throw "PowerShell executable was not found."
}

$serverCommand = "& `"$startScript`""

Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-ExecutionPolicy", "Bypass",
    "-Command", $serverCommand
)

Write-Host "Starting frontend server in a new PowerShell window..."
Start-Sleep -Seconds 5
Start-Process $url
Write-Host "Opened $url in your default browser."

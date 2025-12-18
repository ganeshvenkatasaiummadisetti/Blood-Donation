# run_app.ps1
# Start Flask app in a detached background process that survives VS Code closure

$venv_activate = ".\.venv\Scripts\Activate.ps1"
$app_script = "app.py"
$project_root = Get-Location

# Check if venv exists
if (-not (Test-Path $venv_activate)) {
    Write-Host "ERROR: Virtual environment not found at $venv_activate" -ForegroundColor Red
    exit 1
}

# Check if app.py exists
if (-not (Test-Path $app_script)) {
    Write-Host "ERROR: app.py not found" -ForegroundColor Red
    exit 1
}

Write-Host "Starting LifeFlow app in background..." -ForegroundColor Green

# Start in a detached process that survives terminal closure
$process = Start-Process `
    -FilePath powershell.exe `
    -ArgumentList @(
        "-NoExit",
        "-Command",
        "cd `'$project_root`'; & `'$venv_activate`'; python `'$app_script`'"
    ) `
    -WindowStyle Hidden `
    -PassThru

Write-Host "✓ App started with PID: $($process.Id)" -ForegroundColor Green
Write-Host "✓ Flask is running at http://127.0.0.1:5000" -ForegroundColor Green
Write-Host "✓ App will continue running even after closing VS Code" -ForegroundColor Green
Write-Host ""
Write-Host "To stop the app later, use:" -ForegroundColor Yellow
Write-Host "  Stop-Process -Id $($process.Id)" -ForegroundColor Yellow
Write-Host "  OR kill in Task Manager (process: python.exe)" -ForegroundColor Yellow

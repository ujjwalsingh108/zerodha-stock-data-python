# Daily Token Refresh Script for Zerodha Kite + Supabase
# Run this every morning before market hours (before 9 AM)

Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "  ZERODHA KITE TOKEN REFRESH" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

# Check if virtual environment exists
if (!(Test-Path ".\.venv")) {
    Write-Host "ERROR: Virtual environment not found!" -ForegroundColor Red
    Write-Host "Please run: python -m venv .venv" -ForegroundColor Yellow
    exit 1
}

# Activate virtual environment
Write-Host "Activating virtual environment..." -ForegroundColor Yellow
& .\.venv\Scripts\Activate.ps1

# Check if .env file exists
if (!(Test-Path ".\.env")) {
    Write-Host "ERROR: .env file not found!" -ForegroundColor Red
    Write-Host "Please create .env file with your credentials" -ForegroundColor Yellow
    exit 1
}

# Run token refresh script
Write-Host ""
Write-Host "Starting token refresh process..." -ForegroundColor Green
Write-Host ""

python refresh_kite_token.py

$exitCode = $LASTEXITCODE

Write-Host ""
if ($exitCode -eq 0) {
    Write-Host "============================================================" -ForegroundColor Green
    Write-Host "  TOKEN REFRESH COMPLETED SUCCESSFULLY!" -ForegroundColor Green
    Write-Host "============================================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "Next steps:" -ForegroundColor Cyan
    Write-Host "  1. Your token is now saved in Supabase" -ForegroundColor White
    Write-Host "  2. Edge function will use this token for data collection" -ForegroundColor White
    Write-Host "  3. Token is valid until 6 AM tomorrow" -ForegroundColor White
    Write-Host ""
    Write-Host "To verify, check:" -ForegroundColor Cyan
    Write-Host "  - Supabase dashboard -> kite_tokens table" -ForegroundColor White
    Write-Host "  - Run: python test_edge_function.py" -ForegroundColor White
    Write-Host ""
} else {
    Write-Host "============================================================" -ForegroundColor Red
    Write-Host "  TOKEN REFRESH FAILED!" -ForegroundColor Red
    Write-Host "============================================================" -ForegroundColor Red
    Write-Host ""
    Write-Host "Please check the error message above and try again" -ForegroundColor Yellow
    Write-Host ""
}

Write-Host "Press any key to exit..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")

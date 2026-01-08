#!/bin/bash

# Daily Token Refresh Script for Zerodha Kite + Supabase
# Run this every morning before market hours (before 9 AM)

echo ""
echo "============================================================"
echo "  ZERODHA KITE TOKEN REFRESH"
echo "============================================================"
echo ""

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "ERROR: Virtual environment not found!"
    echo "Please run: python -m venv .venv"
    exit 1
fi

# Activate virtual environment
echo "Activating virtual environment..."
source .venv/bin/activate

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "ERROR: .env file not found!"
    echo "Please create .env file with your credentials"
    exit 1
fi

# Run token refresh script
echo ""
echo "Starting token refresh process..."
echo ""

python refresh_kite_token.py

exitCode=$?

echo ""
if [ $exitCode -eq 0 ]; then
    echo "============================================================"
    echo "  TOKEN REFRESH COMPLETED SUCCESSFULLY!"
    echo "============================================================"
    echo ""
    echo "Next steps:"
    echo "  1. Your token is now saved in Supabase"
    echo "  2. Edge function will use this token for data collection"
    echo "  3. Token is valid until 6 AM tomorrow"
    echo ""
    echo "To verify, check:"
    echo "  - Supabase dashboard -> kite_tokens table"
    echo "  - Run: python test_edge_function.py"
    echo ""
else
    echo "============================================================"
    echo "  TOKEN REFRESH FAILED!"
    echo "============================================================"
    echo ""
    echo "Please check the error message above and try again"
    echo ""
fi

echo "Press Enter to exit..."
read

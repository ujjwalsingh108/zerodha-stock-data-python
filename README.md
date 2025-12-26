# Zerodha Kite Connect Integration

This project demonstrates integration with Zerodha's Kite Connect API to fetch historical data and live market data.

## Features

1. Fetch instruments/symbols from Zerodha
2. Get historical 5-minute OHLC data
3. Stream live tick-by-tick data via WebSocket

## Setup

### 1. Get Kite Connect API Credentials

**Important:** To use Zerodha's API, you need Kite Connect credentials (not just login credentials):

1. Go to https://kite.trade/
2. Sign up for Kite Connect (costs ₹2000/month)
3. Create an app to get your **API Key** and **API Secret**

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Credentials

1. Copy `.env.example` to `.env`
2. Add your API Key and API Secret from Kite Connect
3. Your Client ID and Password are already filled in

```bash
cp .env.example .env
```

### 4. Run the Application

```bash
# First time - will open browser for login
python main.py

# After authentication, access token is saved
python main.py
```

## Files

- `config.py` - Configuration and credential management
- `auth.py` - Authentication handling
- `fetch_instruments.py` - Fetch symbols from Zerodha
- `fetch_historical.py` - Get historical 5-minute data
- `live_ticker.py` - WebSocket for live tick data
- `main.py` - Main orchestration script

## Note on Authentication

Zerodha's Kite Connect API requires:
- **API Key** and **API Secret** (from Kite Connect dashboard)
- **Request Token** (obtained through OAuth login flow)
- **Access Token** (generated from request token, valid for one day)

The application will:
1. Open a browser for you to login with your Client ID and Password
2. Generate an access token
3. Save the token for reuse (valid until end of day)

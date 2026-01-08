# Zerodha Kite + Supabase Integration

This project integrates Zerodha Kite Connect API with Supabase Edge Functions to automatically fetch and store historical OHLCV data.

## 🚀 Features

- **Automated Data Fetching**: Fetch 5-minute OHLCV data from Zerodha Kite
- **Token Management**: Handle Kite access token expiration gracefully
- **Supabase Storage**: Store historical data in Supabase PostgreSQL
- **Edge Function**: Serverless function for automated data collection
- **Local Testing**: Scripts to test locally before deployment

---

## 📋 Prerequisites

1. **Zerodha Kite Connect Account** (₹2000/month)
   - Sign up at: https://kite.trade/
   - Create an app to get API Key and Secret

2. **Supabase Account** (Free tier available)
   - Sign up at: https://supabase.com/

3. **Python 3.12+** (for local scripts)
   - kiteconnect
   - supabase-py
   - python-dotenv

---

## 🔧 Setup

### 1. Database Setup

Run the migrations in your Supabase SQL Editor:

```sql
-- Run these migrations in order:
-- 1. Create kite_tokens table
-- File: supabase/migrations/20260105_create_kite_tokens_table.sql

-- 2. Update symbols table
-- File: supabase/migrations/20260105_update_symbols_table.sql
```

### 2. Environment Variables

Create a `.env` file in the project root:

```env
# Zerodha Kite Connect API Credentials
API_KEY=your_api_key_here
API_SECRET=your_api_secret_here
CLIENT_ID=your_client_id_here
PASSWORD=your_password_here

# Supabase Credentials
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_SERVICE_ROLE_KEY=your_service_role_key_here
```

### 3. Populate Symbols Table

Before running the edge function, populate your `symbols` table with the stocks you want to track:

```sql
INSERT INTO symbols (symbol, instrument_token, exchange, segment) VALUES
('RELIANCE', '738561', 'NSE', 'NSE'),
('TCS', '2953217', 'NSE', 'NSE'),
('HDFCBANK', '341249', 'NSE', 'NSE'),
('INFY', '408064', 'NSE', 'NSE'),
('ICICIBANK', '1270529', 'NSE', 'NSE'),
('HINDUNILVR', '356865', 'NSE', 'NSE'),
('ITC', '424961', 'NSE', 'NSE'),
('SBIN', '779521', 'NSE', 'NSE'),
('BHARTIARTL', '2714625', 'NSE', 'NSE'),
('KOTAKBANK', '492033', 'NSE', 'NSE');
```

You can get instrument tokens by running `fetch_instruments.py` locally.

---

## 🔑 Token Management Solution

### The Problem

Zerodha Kite access tokens:
- ❌ Expire daily at 6 AM
- ❌ Require manual login with 2FA
- ❌ Cannot be auto-refreshed programmatically

### The Solution

**Two-Step Process:**

#### Step 1: Daily Token Refresh (Manual - Once per day)

Run the token refresh script every morning before market hours:

```bash
python refresh_kite_token.py
```

This script will:
1. Open browser for Zerodha login
2. Prompt you to paste the redirect URL after login
3. Generate a new access token
4. Save it to Supabase `kite_tokens` table
5. Update your local `.env` file

**⏰ Best Time to Run:** Before 9 AM daily (before market opens)

#### Step 2: Automated Data Fetching (Automatic)

Once the token is refreshed, the Edge Function runs automatically:

- Fetches the latest token from `kite_tokens` table
- Collects 5-minute OHLCV data for all symbols
- Stores data in `historical_prices` table
- Runs on schedule (e.g., every 5 minutes during market hours)

---

## 📦 Deploy to Supabase

### 1. Install Supabase CLI

```bash
# Windows (via scoop)
scoop install supabase

# macOS
brew install supabase/tap/supabase

# Or use npm
npm install -g supabase
```

### 2. Login to Supabase

```bash
supabase login
```

### 3. Link to your project

```bash
supabase link --project-ref your-project-ref
```

### 4. Set Environment Variables

In Supabase Dashboard → Edge Functions → Secrets:

```
KITE_API_KEY=your_api_key_here
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_SERVICE_ROLE_KEY=your_service_role_key_here
```

### 5. Deploy the Edge Function

```bash
supabase functions deploy zerodha-auto-fetch
```

### 6. Schedule the Function (Using Supabase Cron)

Create a cron job to run the function every 5 minutes during market hours (9:15 AM - 3:30 PM):

```sql
-- In Supabase SQL Editor
SELECT cron.schedule(
  'fetch-zerodha-data',
  '*/5 9-15 * * 1-5',  -- Every 5 mins, 9 AM-3 PM, Mon-Fri
  $$
  SELECT
    net.http_post(
      url:='https://your-project.supabase.co/functions/v1/zerodha-auto-fetch',
      headers:='{"Content-Type": "application/json", "Authorization": "Bearer YOUR_SERVICE_ROLE_KEY"}'::jsonb,
      body:='{}'::jsonb
    ) as request_id;
  $$
);
```

---

## 🧪 Testing Locally

### Test Token Refresh

```bash
python refresh_kite_token.py
```

### Test Edge Function Locally

```bash
# Start local Supabase
supabase functions serve zerodha-auto-fetch

# In another terminal, trigger the function
curl -i --location --request POST 'http://localhost:54321/functions/v1/zerodha-auto-fetch' \
  --header 'Authorization: Bearer YOUR_SERVICE_ROLE_KEY' \
  --header 'Content-Type: application/json'
```

### Test Python Scripts

```bash
# Fetch instruments
python fetch_instruments.py

# Fetch historical data
python fetch_historical.py

# Run main app
python main.py
```

---

## 📊 Database Schema

### `kite_tokens` Table

```sql
CREATE TABLE kite_tokens (
    id BIGSERIAL PRIMARY KEY,
    access_token TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    expires_at TIMESTAMPTZ NOT NULL,
    is_active BOOLEAN DEFAULT TRUE
);
```

### `symbols` Table

```sql
CREATE TABLE symbols (
    id BIGSERIAL PRIMARY KEY,
    symbol TEXT NOT NULL UNIQUE,
    instrument_token TEXT NOT NULL,
    exchange TEXT,
    segment TEXT
);
```

### `historical_prices` Table

```sql
CREATE TABLE historical_prices (
    id BIGSERIAL PRIMARY KEY,
    symbol TEXT NOT NULL,
    date DATE NOT NULL,
    time TIME NOT NULL,
    open NUMERIC NOT NULL,
    high NUMERIC NOT NULL,
    low NUMERIC NOT NULL,
    close NUMERIC NOT NULL,
    volume INTEGER NOT NULL,
    open_interest INTEGER DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(symbol, date, time)
);
```

### `auto_fetch_logs` Table

```sql
CREATE TABLE auto_fetch_logs (
    id BIGSERIAL PRIMARY KEY,
    executed_at TIMESTAMPTZ NOT NULL,
    success BOOLEAN NOT NULL,
    data JSONB,
    config JSONB,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

---

## 🔄 Daily Workflow

### Morning Routine (Before 9 AM)

```bash
# 1. Refresh Kite token
python refresh_kite_token.py

# 2. Verify token was saved
# Check Supabase dashboard → kite_tokens table
```

### Automated During Market Hours

- Edge Function runs every 5 minutes
- Fetches latest data for all symbols
- Stores in `historical_prices` table
- Logs execution in `auto_fetch_logs`

### Monitor & Debug

```sql
-- Check recent logs
SELECT * FROM auto_fetch_logs 
ORDER BY executed_at DESC 
LIMIT 10;

-- Check token validity
SELECT access_token, created_at, expires_at 
FROM kite_tokens 
ORDER BY created_at DESC 
LIMIT 1;

-- Check latest data
SELECT symbol, date, time, close, volume 
FROM historical_prices 
WHERE date = CURRENT_DATE 
ORDER BY symbol, time DESC;
```

---

## 🚨 Troubleshooting

### Token Expired Error

```
Error: Access token has expired. Please run token refresh script.
```

**Solution:** Run `python refresh_kite_token.py`

### No Symbols Found

```
Error: No symbols found in database
```

**Solution:** Insert symbols into the `symbols` table (see Setup step 3)

### Rate Limit Exceeded

```
Error: HTTP 429: Too Many Requests
```

**Solution:** Reduce batch size or increase delay between batches in edge function

### Invalid Instrument Token

```
Error: Invalid instrument_token
```

**Solution:** Update instrument tokens by running `fetch_instruments.py` and updating the database

---

## 📝 Additional Scripts

### Install Python Dependencies

```bash
pip install -r requirements.txt
```

### Add to requirements.txt

```txt
kiteconnect>=4.2.0
pandas>=1.5.0
python-dotenv>=0.20.0
supabase>=2.0.0
```

---

## 🔐 Security Notes

1. **Never commit `.env` file** - Add to `.gitignore`
2. **Use Service Role Key** only in server-side code (Edge Functions)
3. **Rotate API keys** periodically
4. **Monitor API usage** in Zerodha dashboard
5. **Set up Row Level Security (RLS)** in Supabase for production

---

## 📚 Resources

- [Zerodha Kite Connect API Docs](https://kite.trade/docs/connect/v3/)
- [Supabase Edge Functions Docs](https://supabase.com/docs/guides/functions)
- [Supabase Cron Jobs](https://supabase.com/docs/guides/database/extensions/pg_cron)

---

## 🤝 Support

For issues or questions:
- Zerodha API: https://kite.trade/support
- Supabase: https://supabase.com/support

---

## 📄 License

This project is for educational purposes. Ensure compliance with Zerodha's API terms of service.

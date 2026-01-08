# Zerodha Kite + Supabase Quick Start Guide

This guide will help you set up automated OHLCV data fetching from Zerodha Kite to Supabase in under 30 minutes.

## 🎯 Quick Start (30 Minutes)

### Prerequisites Check ✓

- [ ] Zerodha Kite Connect account (₹2000/month) - [Sign up](https://kite.trade/)
- [ ] Supabase account (Free tier works) - [Sign up](https://supabase.com/)
- [ ] Python 3.12+ installed
- [ ] Git installed

---

## Step-by-Step Setup

### 1️⃣ Clone & Install (5 minutes)

```bash
# Clone the repository
git clone https://github.com/ujjwalsingh108/zerodha-stock-data-python.git
cd zerodha-stock-data-python

# Create virtual environment
python -m venv .venv

# Activate virtual environment
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2️⃣ Configure Credentials (5 minutes)

Edit `.env` file:

```env
# Zerodha Kite Connect (from https://kite.trade/apps)
API_KEY=your_api_key_here
API_SECRET=your_api_secret_here
CLIENT_ID=your_zerodha_client_id
PASSWORD=your_zerodha_password

# Supabase (from https://supabase.com/dashboard/project/_/settings/api)
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_SERVICE_ROLE_KEY=your_service_role_key_here
```

### 3️⃣ Setup Supabase Database (5 minutes)

1. Go to your Supabase dashboard
2. Click on "SQL Editor"
3. Run these migrations:

**Migration 1: Create kite_tokens table**
```sql
-- Copy contents from: supabase/migrations/20260105_create_kite_tokens_table.sql
```

**Migration 2: Update symbols table**
```sql
-- Copy contents from: supabase/migrations/20260105_update_symbols_table.sql
```

### 4️⃣ Populate Symbols (3 minutes)

```bash
# This will fetch instruments from Kite and upload to Supabase
python upload_symbols_to_supabase.py
```

The script will:
- Authenticate with Kite (browser will open)
- Fetch top 10 NSE stocks
- Upload to Supabase symbols table

### 5️⃣ Get Access Token (2 minutes)

```bash
# Run daily before market hours
python refresh_kite_token.py
```

The script will:
- Open browser for Kite login
- Generate new access token
- Save to Supabase (valid until 6 AM next day)
- Update local .env file

### 6️⃣ Deploy Edge Function (10 minutes)

```bash
# Install Supabase CLI
# Windows (via scoop):
scoop install supabase

# macOS:
brew install supabase/tap/supabase

# Login to Supabase
supabase login

# Link to your project
supabase link --project-ref your-project-ref

# Deploy the edge function
supabase functions deploy zerodha-auto-fetch
```

**Set environment variables in Supabase Dashboard:**

1. Go to Edge Functions → zerodha-auto-fetch → Settings
2. Add these secrets:
   - `KITE_API_KEY`: Your Kite API key
   - `SUPABASE_URL`: Your Supabase URL
   - `SUPABASE_SERVICE_ROLE_KEY`: Your service role key

### 7️⃣ Schedule Automated Fetching (5 minutes)

In Supabase SQL Editor, run:

```sql
-- Schedule to run every 5 minutes during market hours (9:15 AM - 3:30 PM, Mon-Fri)
SELECT cron.schedule(
  'fetch-zerodha-data',
  '*/5 9-15 * * 1-5',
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

**Important:** Replace:
- `your-project.supabase.co` with your actual Supabase URL
- `YOUR_SERVICE_ROLE_KEY` with your actual service role key

---

## ✅ Verification

### Check if everything is working:

```sql
-- 1. Check if token is saved
SELECT access_token, created_at, expires_at 
FROM kite_tokens 
ORDER BY created_at DESC 
LIMIT 1;

-- 2. Check symbols
SELECT symbol, instrument_token 
FROM symbols 
LIMIT 10;

-- 3. Check recent data (after market hours)
SELECT symbol, date, time, close, volume 
FROM historical_prices 
WHERE date = CURRENT_DATE 
ORDER BY time DESC 
LIMIT 20;

-- 4. Check logs
SELECT executed_at, success, data->>'processedSymbols' as processed 
FROM auto_fetch_logs 
ORDER BY executed_at DESC 
LIMIT 5;
```

---

## 🔄 Daily Workflow

### Morning (Before 9 AM) - **2 minutes**

```bash
# Refresh Kite token (required daily)
python refresh_kite_token.py
```

### During Market Hours - **Automated** ✨

- Edge function runs every 5 minutes automatically
- Fetches 5-minute OHLCV data for all symbols
- Stores in Supabase

### End of Day - **No action needed** 🎉

---

## 🐛 Troubleshooting

### Problem: Token expired error

**Solution:**
```bash
python refresh_kite_token.py
```

### Problem: No data being fetched

**Check:**
1. Is it market hours? (9:15 AM - 3:30 PM, Mon-Fri)
2. Run verification SQL queries above
3. Check edge function logs in Supabase dashboard

### Problem: Edge function fails

**Check:**
1. Environment variables are set correctly
2. Token is valid (not expired)
3. Symbols table has data

---

## 📊 What You Get

After setup, you'll have:

✅ **Automated data collection** every 5 minutes during market hours  
✅ **Historical 5-minute OHLCV data** for 10+ stocks  
✅ **Execution logs** for monitoring  
✅ **Scalable infrastructure** on Supabase  

---

## 💰 Cost Estimate

| Service | Plan | Cost |
|---------|------|------|
| Zerodha Kite Connect | Required | ₹2,000/month |
| Supabase | Free Tier | ₹0 (enough for 250 symbols) |
| **Total** | | **₹2,000/month** |

---

## 🚀 Next Steps

1. **Add more symbols**: Edit `upload_symbols_to_supabase.py` to fetch more stocks
2. **Build analytics**: Query `historical_prices` table for analysis
3. **Create alerts**: Set up price alerts using Supabase Functions
4. **Backfill data**: Modify edge function to fetch historical data for past days

---

## 📚 Full Documentation

For detailed documentation, see: [SUPABASE_DEPLOYMENT_GUIDE.md](SUPABASE_DEPLOYMENT_GUIDE.md)

---

## 🆘 Need Help?

- **Zerodha API Issues**: https://kite.trade/support
- **Supabase Issues**: https://supabase.com/support
- **Code Issues**: Create an issue on GitHub

---

**🎉 Congratulations! You're now automatically collecting real-time stock data from Zerodha!**

# Zerodha Kite Connect + Supabase Integration

Automated OHLCV data collection from Zerodha Kite API, stored in Supabase with serverless Edge Functions.

## 🚀 Features

### Local Scripts
1. ✅ Fetch instruments/symbols from Zerodha
2. ✅ Get historical 5-minute OHLC data
3. ✅ Stream live tick-by-tick data via WebSocket

### Supabase Integration (NEW!)
4. ✅ **Automated data collection** with Edge Functions
5. ✅ **Token management** for daily access token refresh
6. ✅ **PostgreSQL storage** for historical data
7. ✅ **Scheduled execution** during market hours
8. ✅ **Monitoring & logging** for all operations

---

## 📚 Documentation

- **Quick Start**: [QUICK_START.md](QUICK_START.md) - 30-minute setup guide
- **Full Guide**: [SUPABASE_DEPLOYMENT_GUIDE.md](SUPABASE_DEPLOYMENT_GUIDE.md) - Complete documentation
- **Project Summary**: [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) - Architecture & implementation details

---

## 🎯 Quick Start

### Option 1: Supabase Automated (Recommended)

Perfect for production use with automated data collection:

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Configure .env with Zerodha + Supabase credentials
# (See QUICK_START.md for detailed steps)

# 3. Set up Supabase database
# Run migrations in Supabase SQL Editor

# 4. Upload symbols to database
python upload_symbols_to_supabase.py

# 5. Refresh token (run daily before 9 AM)
python refresh_kite_token.py

# 6. Deploy edge function
supabase functions deploy zerodha-auto-fetch

# 7. Done! Data collection runs automatically every 5 minutes
```

👉 **See [QUICK_START.md](QUICK_START.md) for detailed step-by-step instructions**

### Option 2: Local Scripts Only

Perfect for testing and development:

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Configure .env with Zerodha credentials

# 3. Run the application
python main.py
```

---

## 🔑 Token Management Solution

### The Challenge
- Zerodha Kite access tokens expire daily at 6 AM
- Require manual 2FA authentication
- Cannot be auto-refreshed

### The Solution
**Two-step process:**

#### Step 1: Daily Token Refresh (2 minutes)
```bash
# Windows
.\refresh_token.ps1

# macOS/Linux
./refresh_token.sh

# Or directly
python refresh_kite_token.py
```

#### Step 2: Automated Collection
- Edge function reads token from Supabase
- Runs every 5 minutes during market hours
- Stores data automatically
- No manual intervention needed ✨

---

## 📦 Project Structure

### Core Files
- `auth.py` - Zerodha authentication handler
- `config.py` - Configuration management
- `fetch_instruments.py` - Fetch trading symbols
- `fetch_historical.py` - Fetch historical OHLC data
- `main.py` - Main application entry point

### Supabase Integration (NEW!)
- `supabase/functions/zerodha-auto-fetch/` - Edge function for automated data collection
- `supabase/migrations/` - Database schema migrations
- `refresh_kite_token.py` - Daily token refresh script
- `upload_symbols_to_supabase.py` - Upload symbols to database
- `test_edge_function.py` - Test suite for edge function

### Helper Scripts
- `refresh_token.ps1` / `refresh_token.sh` - Convenient token refresh
- `requirements.txt` - Python dependencies

---

## 🔧 Setup

### Prerequisites

1. **Zerodha Kite Connect** (₹2000/month)
   - Sign up: https://kite.trade/
   - Create app for API Key & Secret

2. **Supabase Account** (Free tier works)
   - Sign up: https://supabase.com/

3. **Python 3.12+**
   - With pip and venv

### Installation

```bash
# Clone repository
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

### Configuration

Edit `.env` file:

```env
# Zerodha Kite Connect API
API_KEY=your_api_key_here
API_SECRET=your_api_secret_here
CLIENT_ID=your_client_id
PASSWORD=your_password

# Supabase (for automated collection)
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_SERVICE_ROLE_KEY=your_service_role_key
```

---

## 🎬 Usage

### Local Scripts

```bash
# Fetch instruments
python fetch_instruments.py

# Fetch historical data
python fetch_historical.py

# Run main app (fetches + displays data)
python main.py
```

### Supabase Automated Collection

```bash
# Morning routine (before 9 AM)
python refresh_kite_token.py

# Rest is automated - edge function runs every 5 minutes
# Monitor via Supabase dashboard
```

---

## 📊 What You Get

### Data Collection
- ✅ 5-minute OHLCV data for 10+ stocks (expandable to 250+)
- ✅ Automated collection every 5 minutes during market hours
- ✅ Permanent storage in PostgreSQL
- ✅ Execution logs and monitoring

### Database Tables
- `symbols` - Trading symbols with instrument tokens
- `kite_tokens` - Access tokens (auto-managed)
- `historical_prices` - OHLCV data
- `auto_fetch_logs` - Execution logs

---

## 🧪 Testing

```bash
# Test all components before deployment
python test_edge_function.py

# Test edge function locally (requires Supabase CLI)
supabase functions serve zerodha-auto-fetch
```

---

## 💰 Cost

| Service | Plan | Cost |
|---------|------|------|
| Zerodha Kite Connect | Required | ₹2,000/month |
| Supabase | Free Tier | ₹0 |
| **Total** | | **₹2,000/month** |

Free tier is sufficient for 250 symbols with 5-minute data.

---

## 🚨 Troubleshooting

### Token Expired
```bash
python refresh_kite_token.py
```

### No Symbols Found
```bash
python upload_symbols_to_supabase.py
```

### Edge Function Fails
1. Check token validity in Supabase
2. Verify environment variables
3. Check edge function logs

See [SUPABASE_DEPLOYMENT_GUIDE.md](SUPABASE_DEPLOYMENT_GUIDE.md) for detailed troubleshooting.

---

## 📚 Files

### Local Scripts
- `config.py` - Configuration and credential management
- `auth.py` - Authentication handling
- `fetch_instruments.py` - Fetch symbols from Zerodha
- `fetch_historical.py` - Get historical 5-minute data
- `live_ticker.py` - WebSocket for live tick data
- `main.py` - Main orchestration script

### Supabase Integration
- `supabase/functions/zerodha-auto-fetch/index.ts` - Edge function
- `refresh_kite_token.py` - Daily token refresh
- `upload_symbols_to_supabase.py` - Symbol uploader
- `test_edge_function.py` - Test suite

---

## 🔐 Security

- ✅ Access tokens stored server-side (Supabase)
- ✅ `.env` file excluded from git
- ✅ Service role key never exposed
- ✅ Authorization validation in edge function

---

## 📖 Resources

- [Zerodha Kite API Docs](https://kite.trade/docs/connect/v3/)
- [Supabase Documentation](https://supabase.com/docs)
- [Edge Functions Guide](https://supabase.com/docs/guides/functions)

---

## 🤝 Contributing

Contributions welcome! Please read the documentation first.

---

## 📄 License

This project is for educational purposes. Ensure compliance with Zerodha's API terms.

---

## 🆘 Support

- **Zerodha API**: https://kite.trade/support
- **Supabase**: https://supabase.com/support
- **Issues**: Create an issue on GitHub

---

**⭐ Star this repo if you find it helpful!**

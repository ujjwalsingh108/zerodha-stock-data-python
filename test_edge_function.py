"""
Test Edge Function Locally
This script simulates what the edge function does, useful for testing before deployment.
"""
import os
from datetime import datetime, timedelta
from dotenv import load_dotenv
from kiteconnect import KiteConnect
from supabase import create_client, Client

# Load environment variables
load_dotenv()

# Credentials
API_KEY = os.getenv('API_KEY')
ACCESS_TOKEN = os.getenv('ACCESS_TOKEN')
SUPABASE_URL = os.getenv('SUPABASE_URL')
SUPABASE_KEY = os.getenv('SUPABASE_SERVICE_ROLE_KEY')

def test_token_from_supabase():
    """Test fetching token from Supabase"""
    print("\n" + "="*70)
    print("TEST 1: Fetch Token from Supabase")
    print("="*70)
    
    try:
        supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
        
        result = supabase.table('kite_tokens').select('access_token, expires_at').order('created_at', desc=True).limit(1).execute()
        
        if result.data and len(result.data) > 0:
            token_data = result.data[0]
            expires_at = datetime.fromisoformat(token_data['expires_at'].replace('Z', '+00:00'))
            now = datetime.now(expires_at.tzinfo)
            
            print(f"✓ Token found in Supabase")
            print(f"  Token: {token_data['access_token'][:20]}...")
            print(f"  Expires at: {expires_at}")
            print(f"  Is valid: {now < expires_at}")
            
            return token_data['access_token']
        else:
            print("✗ No token found in Supabase")
            print("  Please run: python refresh_kite_token.py")
            return None
            
    except Exception as e:
        print(f"✗ Error: {e}")
        return None

def test_fetch_symbols():
    """Test fetching symbols from Supabase"""
    print("\n" + "="*70)
    print("TEST 2: Fetch Symbols from Supabase")
    print("="*70)
    
    try:
        supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
        
        result = supabase.table('symbols').select('symbol, instrument_token').limit(10).execute()
        
        if result.data and len(result.data) > 0:
            print(f"✓ Found {len(result.data)} symbols")
            for i, symbol in enumerate(result.data, 1):
                print(f"  {i:2}. {symbol['symbol']:15} | Token: {symbol['instrument_token']}")
            return result.data
        else:
            print("✗ No symbols found in Supabase")
            print("  Please run: python upload_symbols_to_supabase.py")
            return []
            
    except Exception as e:
        print(f"✗ Error: {e}")
        return []

def test_fetch_historical_data(access_token, symbols):
    """Test fetching historical data from Kite"""
    print("\n" + "="*70)
    print("TEST 3: Fetch Historical Data from Kite")
    print("="*70)
    
    if not access_token or not symbols:
        print("✗ Skipping test (missing token or symbols)")
        return False
    
    try:
        kite = KiteConnect(api_key=API_KEY)
        kite.set_access_token(access_token)
        
        # Test with first symbol
        test_symbol = symbols[0]
        symbol_name = test_symbol['symbol']
        instrument_token = int(test_symbol['instrument_token'])
        
        # Get today's data
        today = datetime.now()
        from_date = today.replace(hour=9, minute=0, second=0, microsecond=0)
        to_date = today.replace(hour=15, minute=30, second=0, microsecond=0)
        
        print(f"\nFetching data for {symbol_name} (Token: {instrument_token})")
        print(f"  Period: {from_date.strftime('%Y-%m-%d %H:%M')} to {to_date.strftime('%Y-%m-%d %H:%M')}")
        
        data = kite.historical_data(
            instrument_token=instrument_token,
            from_date=from_date,
            to_date=to_date,
            interval="5minute"
        )
        
        if data:
            print(f"✓ Fetched {len(data)} candles")
            print(f"\n  Sample data (first 3 candles):")
            for i, candle in enumerate(data[:3], 1):
                print(f"    {i}. Time: {candle['date']}, Close: {candle['close']}, Volume: {candle['volume']}")
            return True
        else:
            print(f"✗ No data available (market might be closed)")
            return False
            
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def test_save_to_supabase(access_token, symbols):
    """Test saving data to Supabase"""
    print("\n" + "="*70)
    print("TEST 4: Save Data to Supabase")
    print("="*70)
    
    if not access_token or not symbols:
        print("✗ Skipping test (missing token or symbols)")
        return False
    
    try:
        kite = KiteConnect(api_key=API_KEY)
        kite.set_access_token(access_token)
        supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
        
        # Test with first symbol
        test_symbol = symbols[0]
        symbol_name = test_symbol['symbol']
        instrument_token = int(test_symbol['instrument_token'])
        
        # Get recent data
        today = datetime.now()
        from_date = today - timedelta(days=1)
        to_date = today
        
        print(f"\nFetching and saving data for {symbol_name}")
        
        data = kite.historical_data(
            instrument_token=instrument_token,
            from_date=from_date,
            to_date=to_date,
            interval="5minute"
        )
        
        if not data:
            print(f"✗ No data available")
            return False
        
        # Prepare data for insertion
        data_to_insert = []
        for candle in data[:5]:  # Insert only first 5 candles as test
            date_time = candle['date']
            date = date_time.strftime('%Y-%m-%d')
            time = date_time.strftime('%H:%M:%S')
            
            data_to_insert.append({
                'symbol': symbol_name,
                'date': date,
                'time': time,
                'open': float(candle['open']),
                'high': float(candle['high']),
                'low': float(candle['low']),
                'close': float(candle['close']),
                'volume': int(candle['volume']),
                'open_interest': 0
            })
        
        # Insert into Supabase
        result = supabase.table('historical_prices').upsert(
            data_to_insert,
            on_conflict='symbol,date,time'
        ).execute()
        
        print(f"✓ Successfully inserted {len(data_to_insert)} candles")
        print(f"\n  Sample inserted data:")
        for i, row in enumerate(data_to_insert[:3], 1):
            print(f"    {i}. {row['date']} {row['time']}, Close: {row['close']}, Volume: {row['volume']}")
        
        return True
        
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def main():
    """Run all tests"""
    print("\n" + "="*70)
    print("EDGE FUNCTION LOCAL TEST SUITE")
    print("="*70)
    print("\nThis will test all components before deploying to Supabase")
    
    # Test 1: Get token from Supabase
    access_token = test_token_from_supabase()
    
    # Test 2: Get symbols from Supabase
    symbols = test_fetch_symbols()
    
    # Test 3: Fetch data from Kite
    test_fetch_historical_data(access_token, symbols)
    
    # Test 4: Save to Supabase
    test_save_to_supabase(access_token, symbols)
    
    # Summary
    print("\n" + "="*70)
    print("TEST SUMMARY")
    print("="*70)
    print("\n✓ All tests completed")
    print("\nIf all tests passed, you're ready to deploy the edge function!")
    print("\nNext steps:")
    print("1. Deploy edge function: supabase functions deploy zerodha-auto-fetch")
    print("2. Set up cron job in Supabase SQL Editor")
    print("3. Monitor logs in Supabase dashboard")
    print("\n" + "="*70 + "\n")

if __name__ == "__main__":
    main()

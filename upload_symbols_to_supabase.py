"""
Populate Symbols in Supabase Database
This script fetches instruments from Kite and uploads them to Supabase symbols table.
"""
import os
from dotenv import load_dotenv
from fetch_instruments import InstrumentFetcher
from supabase import create_client, Client

# Load environment variables
load_dotenv()

# Supabase credentials
SUPABASE_URL = os.getenv('SUPABASE_URL')
SUPABASE_KEY = os.getenv('SUPABASE_SERVICE_ROLE_KEY')

def upload_symbols_to_supabase(symbols: list):
    """
    Upload symbols to Supabase database
    """
    if not SUPABASE_URL or not SUPABASE_KEY:
        raise ValueError("Supabase credentials not found in .env file")
    
    supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
    
    print(f"\n{'='*70}")
    print("UPLOADING SYMBOLS TO SUPABASE")
    print(f"{'='*70}\n")
    
    # Prepare data for insertion
    data_to_insert = []
    for symbol in symbols:
        data_to_insert.append({
            'symbol': symbol['tradingsymbol'],
            'instrument_token': str(symbol['instrument_token']),
            'exchange': symbol.get('exchange', 'NSE'),
            'segment': symbol.get('segment', 'NSE')
        })
    
    try:
        # Upsert symbols (insert or update if exists)
        result = supabase.table('symbols').upsert(
            data_to_insert,
            on_conflict='symbol'
        ).execute()
        
        print(f"✓ Successfully uploaded {len(data_to_insert)} symbols to Supabase")
        print(f"\nUploaded symbols:")
        for i, symbol in enumerate(data_to_insert, 1):
            print(f"  {i:2}. {symbol['symbol']:15} | Token: {symbol['instrument_token']}")
        
        return True
        
    except Exception as e:
        print(f"✗ Error uploading to Supabase: {e}")
        return False

def main():
    """
    Main function to fetch and upload symbols
    """
    try:
        print(f"\n{'='*70}")
        print("FETCH AND UPLOAD SYMBOLS TO SUPABASE")
        print(f"{'='*70}")
        
        # Step 1: Fetch instruments from Kite
        print("\nStep 1: Fetching symbols from Kite Connect...")
        fetcher = InstrumentFetcher()
        symbols = fetcher.get_top_symbols(exchange="NSE", segment="NSE", count=10)
        
        if not symbols:
            print("✗ No symbols found. Exiting.")
            return False
        
        print(f"✓ Fetched {len(symbols)} symbols from Kite")
        
        # Step 2: Upload to Supabase
        print("\nStep 2: Uploading symbols to Supabase...")
        success = upload_symbols_to_supabase(symbols)
        
        if success:
            print(f"\n{'='*70}")
            print("✓ SYMBOLS UPLOADED SUCCESSFULLY")
            print(f"{'='*70}\n")
            print("Next steps:")
            print("1. Run 'python refresh_kite_token.py' to get access token")
            print("2. Deploy edge function to Supabase")
            print("3. Set up cron job for automated data fetching")
            print(f"\n{'='*70}\n")
            return True
        else:
            print(f"\n{'='*70}")
            print("✗ UPLOAD FAILED")
            print(f"{'='*70}\n")
            return False
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        return False

if __name__ == "__main__":
    main()

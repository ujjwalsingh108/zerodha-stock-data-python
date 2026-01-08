"""
Fetch ALL NSE symbols from Zerodha and upload to Supabase zerodha_symbols table
"""
import os
from dotenv import load_dotenv
from fetch_instruments import InstrumentFetcher
from supabase import create_client, Client
import pandas as pd

# Load environment variables
load_dotenv()

# Supabase credentials
SUPABASE_URL = os.getenv('SUPABASE_URL')
SUPABASE_KEY = os.getenv('SUPABASE_SERVICE_ROLE_KEY')

def upload_all_nse_symbols():
    """
    Fetch all NSE symbols from Zerodha and upload to Supabase
    """
    if not SUPABASE_URL or not SUPABASE_KEY:
        raise ValueError("Supabase credentials not found in .env file")
    
    print(f"\n{'='*70}")
    print("FETCH ALL NSE SYMBOLS AND UPLOAD TO SUPABASE")
    print(f"{'='*70}\n")
    
    try:
        # Step 1: Fetch all instruments from NSE
        print("Step 1: Fetching ALL NSE instruments from Zerodha...")
        fetcher = InstrumentFetcher()
        df = fetcher.fetch_all_instruments(exchange="NSE")
        
        if df is None or df.empty:
            print("✗ No instruments found. Exiting.")
            return False
        
        print(f"✓ Fetched {len(df)} total instruments from NSE")
        
        # Step 2: Filter for equity stocks only (instrument_type == 'EQ')
        print("\nStep 2: Filtering equity stocks (EQ)...")
        equity_df = df[df['instrument_type'] == 'EQ'].copy()
        print(f"✓ Found {len(equity_df)} equity stocks")
        
        # Step 3: Prepare data for Supabase
        print("\nStep 3: Preparing data for Supabase...")
        data_to_insert = []
        
        for _, row in equity_df.iterrows():
            data_to_insert.append({
                'symbol': row['tradingsymbol'],
                'name': row.get('name', row['tradingsymbol']),  # Use tradingsymbol if name not available
                'exchange': row.get('exchange', 'NSE'),
                'type': row.get('instrument_type', 'EQ'),
                'instrument_token': str(row['instrument_token']),
                'segment': row.get('segment', 'NSE'),
                'sector': None  # Zerodha doesn't provide sector info
            })
        
        print(f"✓ Prepared {len(data_to_insert)} records for upload")
        
        # Step 4: Upload to Supabase in batches
        print("\nStep 4: Uploading to Supabase zerodha_symbols table...")
        supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
        
        # Upload in batches of 1000 to avoid timeout
        batch_size = 1000
        total_uploaded = 0
        
        for i in range(0, len(data_to_insert), batch_size):
            batch = data_to_insert[i:i + batch_size]
            
            try:
                result = supabase.table('zerodha_symbols').upsert(
                    batch,
                    on_conflict='symbol'
                ).execute()
                
                total_uploaded += len(batch)
                print(f"  ✓ Uploaded batch {i//batch_size + 1}: {total_uploaded}/{len(data_to_insert)} records")
                
            except Exception as e:
                print(f"  ✗ Error uploading batch {i//batch_size + 1}: {e}")
                continue
        
        print(f"\n{'='*70}")
        print(f"✓ UPLOAD COMPLETE: {total_uploaded} symbols uploaded to Supabase")
        print(f"{'='*70}\n")
        
        # Show sample of uploaded symbols
        print("Sample symbols uploaded:")
        for i, symbol in enumerate(data_to_insert[:10], 1):
            print(f"  {i:2}. {symbol['symbol']:20} | Token: {symbol['instrument_token']:12} | {symbol['name'][:30]}")
        
        if len(data_to_insert) > 10:
            print(f"  ... and {len(data_to_insert) - 10} more symbols")
        
        print(f"\n{'='*70}\n")
        print("Next steps:")
        print("1. Verify data in Supabase dashboard")
        print("2. Run 'python refresh_kite_token.py' to get access token")
        print("3. Deploy edge function to Supabase")
        print(f"\n{'='*70}\n")
        
        return True
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    upload_all_nse_symbols()

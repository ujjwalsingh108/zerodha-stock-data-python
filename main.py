"""
Main script to orchestrate Zerodha data fetching
This script:
1. Authenticates with Zerodha
2. Fetches 10 symbols
3. Gets historical 5-minute data for those symbols
4. Streams live tick-by-tick data via WebSocket
"""
from fetch_instruments import InstrumentFetcher
from fetch_historical import HistoricalDataFetcher
from live_ticker import LiveTickerStream
import time

def print_banner(text):
    """Print a formatted banner"""
    print("\n" + "="*70)
    print(f"  {text}")
    print("="*70)

def main():
    """Main execution function"""
    try:
        print_banner("ZERODHA KITE CONNECT - DATA FETCHING APPLICATION")
        
        # Step 1: Fetch instruments/symbols
        print_banner("STEP 1: FETCHING SYMBOLS")
        fetcher = InstrumentFetcher()
        symbols = fetcher.get_top_symbols(exchange="NSE", segment="NSE", count=10)
        
        if not symbols:
            print("✗ No symbols found. Exiting.")
            return
        
        print(f"\n✓ Successfully fetched {len(symbols)} symbols")
        
        # Display selected symbols
        print("\nSelected Symbols:")
        for i, symbol in enumerate(symbols, 1):
            print(f"  {i:2}. {symbol['tradingsymbol']:15} | Token: {symbol['instrument_token']}")
        
        # Step 2: Fetch historical 5-minute data
        print_banner("STEP 2: FETCHING HISTORICAL 5-MINUTE DATA")
        historical_fetcher = HistoricalDataFetcher()
        historical_data = historical_fetcher.fetch_data_for_symbols(
            symbols=symbols,
            days=5,  # Last 5 days
            interval="5minute"
        )
        
        print(f"\n✓ Successfully fetched historical data for {len(historical_data)} symbols")
        
        # Step 3: Stream live tick data
        print_banner("STEP 3: STREAMING LIVE TICK-BY-TICK DATA")
        
        # Get instrument tokens for streaming
        tokens = [s['instrument_token'] for s in symbols]
        
        print("\nOptions:")
        print("1. Stream for 60 seconds (demo)")
        print("2. Stream continuously (press Ctrl+C to stop)")
        print("3. Skip live streaming")
        
        choice = input("\nEnter your choice (1/2/3): ").strip()
        
        if choice == '1':
            # Stream for 60 seconds
            print("\nStreaming live data for 60 seconds...")
            ticker = LiveTickerStream()
            ticker.start_streaming(instrument_tokens=tokens, duration=60)
            
        elif choice == '2':
            # Stream continuously
            print("\nStreaming live data continuously...")
            print("Press Ctrl+C to stop")
            ticker = LiveTickerStream()
            ticker.start_streaming(instrument_tokens=tokens, duration=0)
            
        else:
            print("\n✓ Skipping live streaming")
        
        # Summary
        print_banner("EXECUTION SUMMARY")
        print(f"✓ Symbols fetched: {len(symbols)}")
        print(f"✓ Historical data: {len(historical_data)} symbols")
        print(f"✓ All data saved to CSV files in current directory")
        print("\nFiles created:")
        print(f"  - instruments_NSE_*.csv")
        for symbol_name in historical_data.keys():
            print(f"  - historical_{symbol_name}_5minute_*.csv")
        
        print_banner("APPLICATION COMPLETED SUCCESSFULLY")
        
    except KeyboardInterrupt:
        print("\n\n✗ Application interrupted by user")
    
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

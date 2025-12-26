"""
Fetch historical 5-minute data from Zerodha
"""
import pandas as pd
from datetime import datetime, timedelta
from auth import get_authenticated_kite

class HistoricalDataFetcher:
    """Fetch historical data from Zerodha"""
    
    def __init__(self):
        self.kite = get_authenticated_kite()
    
    def fetch_historical_data(self, instrument_token, from_date, to_date, interval="5minute"):
        """
        Fetch historical OHLC data
        
        Args:
            instrument_token: Instrument token
            from_date: Start date (datetime object or string 'YYYY-MM-DD')
            to_date: End date (datetime object or string 'YYYY-MM-DD')
            interval: Candle interval (minute, 3minute, 5minute, 10minute, 15minute,
                     30minute, 60minute, day)
        
        Returns:
            DataFrame with OHLC data
        """
        try:
            # Convert string dates to datetime if needed
            if isinstance(from_date, str):
                from_date = datetime.strptime(from_date, '%Y-%m-%d')
            if isinstance(to_date, str):
                to_date = datetime.strptime(to_date, '%Y-%m-%d')
            
            print(f"Fetching {interval} data for token {instrument_token}")
            print(f"  Period: {from_date.date()} to {to_date.date()}")
            
            # Fetch historical data
            data = self.kite.historical_data(
                instrument_token=instrument_token,
                from_date=from_date,
                to_date=to_date,
                interval=interval
            )
            
            if not data:
                print(f"  ✗ No data found")
                return None
            
            # Convert to DataFrame
            df = pd.DataFrame(data)
            print(f"  ✓ Fetched {len(df)} candles")
            
            return df
            
        except Exception as e:
            print(f"  ✗ Error fetching data: {e}")
            return None
    
    def fetch_data_for_symbols(self, symbols, days=5, interval="5minute"):
        """
        Fetch historical data for multiple symbols
        
        Args:
            symbols: List of symbol dictionaries
            days: Number of days of historical data
            interval: Candle interval
        
        Returns:
            Dictionary with symbol as key and DataFrame as value
        """
        print("\n" + "="*60)
        print(f"FETCHING HISTORICAL {interval} DATA")
        print("="*60)
        
        to_date = datetime.now()
        from_date = to_date - timedelta(days=days)
        
        historical_data = {}
        
        for symbol in symbols:
            symbol_name = symbol['tradingsymbol']
            token = symbol['instrument_token']
            
            print(f"\n{symbol_name}:")
            
            df = self.fetch_historical_data(
                instrument_token=token,
                from_date=from_date,
                to_date=to_date,
                interval=interval
            )
            
            if df is not None:
                historical_data[symbol_name] = df
                
                # Save to CSV
                filename = f"historical_{symbol_name}_{interval}_{datetime.now().strftime('%Y%m%d')}.csv"
                df.to_csv(filename, index=False)
                print(f"  ✓ Saved to {filename}")
                
                # Display sample data
                print(f"\n  Latest 3 candles:")
                print(df[['date', 'open', 'high', 'low', 'close', 'volume']].tail(3).to_string(index=False))
        
        print("\n" + "="*60)
        print(f"✓ Fetched data for {len(historical_data)} symbols")
        print("="*60)
        
        return historical_data


def main():
    """Demo: Fetch historical data"""
    try:
        # For demo purposes, let's fetch data for a single symbol
        fetcher = HistoricalDataFetcher()
        
        # Example: Fetch data for Reliance
        # Instrument token for RELIANCE on NSE (you'll need to get this from instruments)
        # This is just an example - the actual token will come from fetch_instruments
        
        print("\nTo fetch historical data, first run fetch_instruments.py")
        print("Or run main.py to execute the complete workflow")
        
    except Exception as e:
        print(f"\n✗ Error: {e}")


if __name__ == "__main__":
    main()

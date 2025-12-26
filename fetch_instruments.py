"""
Fetch instruments/symbols from Zerodha
"""
import pandas as pd
from auth import get_authenticated_kite
from datetime import datetime

class InstrumentFetcher:
    """Fetch and manage Zerodha instruments"""
    
    def __init__(self):
        self.kite = get_authenticated_kite()
    
    def fetch_all_instruments(self, exchange="NSE"):
        """
        Fetch all instruments from Zerodha
        
        Args:
            exchange: Exchange name (NSE, BSE, NFO, etc.)
        
        Returns:
            DataFrame with all instruments
        """
        print(f"\nFetching instruments from {exchange}...")
        
        try:
            instruments = self.kite.instruments(exchange)
            df = pd.DataFrame(instruments)
            
            print(f"✓ Fetched {len(df)} instruments from {exchange}")
            
            # Save to CSV
            filename = f"instruments_{exchange}_{datetime.now().strftime('%Y%m%d')}.csv"
            df.to_csv(filename, index=False)
            print(f"✓ Saved to {filename}")
            
            return df
            
        except Exception as e:
            print(f"✗ Error fetching instruments: {e}")
            raise
    
    def get_top_symbols(self, exchange="NSE", segment="NSE", count=10):
        """
        Get top N liquid symbols from an exchange
        
        Args:
            exchange: Exchange name (NSE, BSE, etc.)
            segment: Segment (NSE for equity, INDICES for indices, etc.)
            count: Number of symbols to return
        
        Returns:
            List of symbol dictionaries
        """
        print(f"\nFetching top {count} symbols from {exchange}...")
        
        try:
            instruments = self.kite.instruments(exchange)
            df = pd.DataFrame(instruments)
            
            # Filter by segment
            if segment:
                df = df[df['segment'] == segment]
            
            # Filter for equity stocks only (exclude indices, etc.)
            df = df[df['instrument_type'] == 'EQ']
            
            # Get most popular stocks (you can customize this logic)
            # For now, let's get some well-known stocks
            popular_symbols = [
                'RELIANCE', 'TCS', 'HDFCBANK', 'INFY', 'ICICIBANK',
                'HINDUNILVR', 'ITC', 'SBIN', 'BHARTIARTL', 'KOTAKBANK',
                'LT', 'AXISBANK', 'BAJFINANCE', 'WIPRO', 'MARUTI'
            ]
            
            symbols = []
            for symbol in popular_symbols:
                matches = df[df['tradingsymbol'] == symbol]
                if not matches.empty:
                    instrument = matches.iloc[0].to_dict()
                    symbols.append(instrument)
                    print(f"  ✓ {instrument['tradingsymbol']} (Token: {instrument['instrument_token']})")
                    if len(symbols) >= count:
                        break
            
            # If we still don't have enough, just get any stocks
            if len(symbols) < count:
                print(f"\nNote: Found only {len(symbols)} symbols from popular list, adding more...")
                remaining = count - len(symbols)
                existing_symbols = [s['tradingsymbol'] for s in symbols]
                additional = df[~df['tradingsymbol'].isin(existing_symbols)].head(remaining)
                
                for _, row in additional.iterrows():
                    instrument = row.to_dict()
                    symbols.append(instrument)
                    print(f"  ✓ {instrument['tradingsymbol']} (Token: {instrument['instrument_token']})")
            
            print(f"\n✓ Selected {len(symbols)} symbols")
            return symbols
            
        except Exception as e:
            print(f"✗ Error fetching symbols: {e}")
            raise
    
    def get_instrument_tokens(self, symbols):
        """
        Get instrument tokens for given symbols
        
        Args:
            symbols: List of instrument dictionaries
        
        Returns:
            List of instrument tokens
        """
        return [s['instrument_token'] for s in symbols]


def main():
    """Demo: Fetch instruments"""
    try:
        fetcher = InstrumentFetcher()
        
        # Fetch top 10 symbols
        symbols = fetcher.get_top_symbols(exchange="NSE", segment="EQ", count=10)
        
        print("\n" + "="*60)
        print("SELECTED SYMBOLS")
        print("="*60)
        for i, symbol in enumerate(symbols, 1):
            print(f"{i}. {symbol['tradingsymbol']:15} | Token: {symbol['instrument_token']}")
        print("="*60)
        
        return symbols
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        return None


if __name__ == "__main__":
    main()

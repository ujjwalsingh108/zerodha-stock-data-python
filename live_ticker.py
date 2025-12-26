"""
WebSocket implementation for live tick-by-tick data from Zerodha
"""
from kiteconnect import KiteTicker
from config import Config
from auth import get_authenticated_kite
import pandas as pd
from datetime import datetime
import time

class LiveTickerStream:
    """Stream live market data via WebSocket"""
    
    def __init__(self):
        self.kite = get_authenticated_kite()
        Config.validate()
        
        self.api_key = Config.API_KEY
        self.access_token = Config.ACCESS_TOKEN
        
        # Initialize KiteTicker
        self.kws = KiteTicker(self.api_key, self.access_token)
        
        # Store tick data
        self.tick_data = {}
        self.tick_count = {}
        
    def on_ticks(self, ws, ticks):
        """Callback when ticks are received"""
        for tick in ticks:
            token = tick['instrument_token']
            
            # Initialize counter if needed
            if token not in self.tick_count:
                self.tick_count[token] = 0
            
            self.tick_count[token] += 1
            
            # Store latest tick
            self.tick_data[token] = tick
            
            # Print tick data
            print(f"\n[{datetime.now().strftime('%H:%M:%S')}] Tick #{self.tick_count[token]} for token {token}")
            print(f"  Last Price: ₹{tick.get('last_price', 'N/A')}")
            print(f"  Volume: {tick.get('volume', 'N/A')}")
            
            if 'depth' in tick:
                # Market depth available
                buy_depth = tick['depth'].get('buy', [])
                sell_depth = tick['depth'].get('sell', [])
                
                if buy_depth and sell_depth:
                    print(f"  Best Bid: ₹{buy_depth[0]['price']} (Qty: {buy_depth[0]['quantity']})")
                    print(f"  Best Ask: ₹{sell_depth[0]['price']} (Qty: {sell_depth[0]['quantity']})")
            
            if 'ohlc' in tick:
                ohlc = tick['ohlc']
                print(f"  OHLC: O={ohlc.get('open')} H={ohlc.get('high')} "
                      f"L={ohlc.get('low')} C={ohlc.get('close')}")
    
    def on_connect(self, ws, response):
        """Callback on successful connection"""
        print("\n" + "="*60)
        print("✓ WebSocket Connected!")
        print("="*60)
        print(f"Subscribing to {len(self.tokens)} instruments...")
        
        # Subscribe to tokens
        ws.subscribe(self.tokens)
        
        # Set mode to full (includes market depth)
        # Modes: quote, ltp, full
        ws.set_mode(ws.MODE_FULL, self.tokens)
        
        print("✓ Subscribed to live ticks")
        print("\nListening for live market data... (Press Ctrl+C to stop)")
        print("="*60)
    
    def on_close(self, ws, code, reason):
        """Callback on connection close"""
        print("\n" + "="*60)
        print("WebSocket Closed")
        print(f"Code: {code}, Reason: {reason}")
        print("="*60)
    
    def on_error(self, ws, code, reason):
        """Callback on error"""
        print("\n" + "="*60)
        print("WebSocket Error")
        print(f"Code: {code}, Reason: {reason}")
        print("="*60)
    
    def on_reconnect(self, ws, attempts_count):
        """Callback on reconnection"""
        print(f"\nReconnecting... (Attempt {attempts_count})")
    
    def on_noreconnect(self, ws):
        """Callback when reconnection failed"""
        print("\n✗ Reconnection failed. Exiting...")
    
    def start_streaming(self, instrument_tokens, duration=60):
        """
        Start streaming live data
        
        Args:
            instrument_tokens: List of instrument tokens to subscribe
            duration: Duration to stream in seconds (0 = infinite)
        """
        self.tokens = instrument_tokens
        
        print("\n" + "="*60)
        print("STARTING LIVE TICK STREAM")
        print("="*60)
        print(f"Tokens: {instrument_tokens}")
        if duration > 0:
            print(f"Duration: {duration} seconds")
        else:
            print("Duration: Infinite (press Ctrl+C to stop)")
        print("="*60)
        
        # Assign callbacks
        self.kws.on_ticks = self.on_ticks
        self.kws.on_connect = self.on_connect
        self.kws.on_close = self.on_close
        self.kws.on_error = self.on_error
        self.kws.on_reconnect = self.on_reconnect
        self.kws.on_noreconnect = self.on_noreconnect
        
        try:
            # Start the websocket in a separate thread if duration is specified
            if duration > 0:
                import threading
                
                ws_thread = threading.Thread(target=self.kws.connect, kwargs={'threaded': True})
                ws_thread.daemon = True
                ws_thread.start()
                
                print(f"\nStreaming for {duration} seconds...")
                time.sleep(duration)
                
                print("\n\nStopping stream...")
                self.kws.close()
                
                # Print summary
                print("\n" + "="*60)
                print("STREAMING SUMMARY")
                print("="*60)
                for token, count in self.tick_count.items():
                    print(f"Token {token}: {count} ticks received")
                print("="*60)
            else:
                # Run forever
                self.kws.connect()
                
        except KeyboardInterrupt:
            print("\n\nStopping stream...")
            self.kws.close()
            
            # Print summary
            print("\n" + "="*60)
            print("STREAMING SUMMARY")
            print("="*60)
            for token, count in self.tick_count.items():
                print(f"Token {token}: {count} ticks received")
            print("="*60)
        
        except Exception as e:
            print(f"\n✗ Error in streaming: {e}")
            self.kws.close()
    
    def get_tick_data(self):
        """Get collected tick data"""
        return self.tick_data


def main():
    """Demo: Stream live data"""
    try:
        print("\nTo stream live data, first run fetch_instruments.py to get instrument tokens")
        print("Or run main.py to execute the complete workflow")
        
    except Exception as e:
        print(f"\n✗ Error: {e}")


if __name__ == "__main__":
    main()

"""
Authentication handler for Zerodha Kite Connect
"""
from kiteconnect import KiteConnect
from config import Config
import webbrowser
from urllib.parse import urlparse, parse_qs

class ZerodhaAuth:
    """Handle Zerodha authentication"""
    
    def __init__(self):
        Config.validate()
        self.api_key = Config.API_KEY
        self.api_secret = Config.API_SECRET
        self.kite = KiteConnect(api_key=self.api_key)
        self.access_token = Config.ACCESS_TOKEN
    
    def get_login_url(self):
        """Get the login URL for authentication"""
        return self.kite.login_url()
    
    def authenticate(self):
        """
        Authenticate with Zerodha
        Returns KiteConnect instance with access token
        """
        # Check if we already have a valid access token
        if self.access_token and self.access_token.strip():
            try:
                self.kite.set_access_token(self.access_token)
                # Test if token is valid
                self.kite.profile()
                print("✓ Using saved access token")
                return self.kite
            except Exception as e:
                print(f"Saved token invalid: {e}")
                print("Need to re-authenticate...")
        
        # Need to authenticate
        print("\n" + "="*60)
        print("ZERODHA AUTHENTICATION REQUIRED")
        print("="*60)
        print("\nSteps to authenticate:")
        print("1. Browser will open with Zerodha login page")
        print("2. Login with your credentials:")
        print(f"   - Client ID: {Config.CLIENT_ID}")
        print(f"   - Password: {Config.PASSWORD}")
        print("3. After login, you'll be redirected to a URL")
        print("4. Copy the ENTIRE redirect URL from browser")
        print("5. Paste it here")
        print("="*60 + "\n")
        
        # Open browser for login
        login_url = self.get_login_url()
        print(f"Opening browser for authentication...")
        print(f"Login URL: {login_url}\n")
        webbrowser.open(login_url)
        
        # Get the redirect URL from user
        print("After logging in, paste the redirect URL here:")
        redirect_url = input("Redirect URL: ").strip()
        
        # Extract request token
        parsed = urlparse(redirect_url)
        params = parse_qs(parsed.query)
        
        if 'request_token' not in params:
            raise ValueError("Invalid redirect URL. Request token not found.")
        
        request_token = params['request_token'][0]
        
        # Generate session
        try:
            data = self.kite.generate_session(request_token, api_secret=self.api_secret)
            self.access_token = data["access_token"]
            self.kite.set_access_token(self.access_token)
            
            # Save the token
            Config.save_access_token(self.access_token)
            
            print("\n✓ Authentication successful!")
            print(f"✓ Access token: {self.access_token[:20]}...")
            
            return self.kite
            
        except Exception as e:
            raise Exception(f"Authentication failed: {e}")
    
    def get_kite_instance(self):
        """Get authenticated KiteConnect instance"""
        return self.authenticate()


def get_authenticated_kite():
    """Helper function to get authenticated Kite instance"""
    auth = ZerodhaAuth()
    return auth.get_kite_instance()

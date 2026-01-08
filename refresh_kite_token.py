"""
Zerodha Kite Token Manager for Supabase
This script handles the Kite Connect authentication and stores the access token in Supabase.

Run this script daily (preferably before market opening) to refresh the Kite access token.
The token is valid until 6 AM the next day.
"""
import os
import webbrowser
from urllib.parse import urlparse, parse_qs
from datetime import datetime, timedelta
from dotenv import load_dotenv
from kiteconnect import KiteConnect
from supabase import create_client, Client

# Load environment variables
load_dotenv()

# Zerodha credentials
API_KEY = os.getenv('API_KEY')
API_SECRET = os.getenv('API_SECRET')

# Supabase credentials
SUPABASE_URL = os.getenv('SUPABASE_URL')
SUPABASE_KEY = os.getenv('SUPABASE_SERVICE_ROLE_KEY')

def authenticate_kite():
    """
    Authenticate with Zerodha Kite and get access token
    """
    print("\n" + "="*70)
    print("ZERODHA KITE TOKEN REFRESH")
    print("="*70)
    
    kite = KiteConnect(api_key=API_KEY)
    
    # Generate login URL
    login_url = kite.login_url()
    
    print("\nSteps:")
    print("1. Browser will open with Zerodha login page")
    print("2. Login with your Zerodha credentials")
    print("3. After successful login, you'll be redirected to a URL")
    print("4. Copy the ENTIRE redirect URL from the browser")
    print("5. Paste it here")
    print("="*70 + "\n")
    
    # Open browser
    print(f"Opening browser: {login_url}")
    webbrowser.open(login_url)
    
    # Get redirect URL from user
    print("\nAfter logging in, paste the redirect URL here:")
    redirect_url = input("Redirect URL: ").strip()
    
    # Extract request token
    parsed = urlparse(redirect_url)
    params = parse_qs(parsed.query)
    
    if 'request_token' not in params:
        raise ValueError("Invalid redirect URL. Request token not found.")
    
    request_token = params['request_token'][0]
    
    # Generate session
    data = kite.generate_session(request_token, api_secret=API_SECRET)
    access_token = data["access_token"]
    
    print(f"\n✓ Access token obtained: {access_token[:20]}...")
    
    return access_token

def save_token_to_supabase(access_token: str):
    """
    Save access token to Supabase
    Kite tokens expire at 6 AM next day
    """
    if not SUPABASE_URL or not SUPABASE_KEY:
        raise ValueError("Supabase credentials not found in .env file")
    
    supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
    
    # Calculate expiry (6 AM next day)
    now = datetime.now()
    tomorrow = now + timedelta(days=1)
    expires_at = tomorrow.replace(hour=6, minute=0, second=0, microsecond=0)
    
    # Save to database
    data = {
        'access_token': access_token,
        'created_at': now.isoformat(),
        'expires_at': expires_at.isoformat()
    }
    
    try:
        result = supabase.table('kite_tokens').insert(data).execute()
        print(f"✓ Token saved to Supabase")
        print(f"✓ Valid until: {expires_at.strftime('%Y-%m-%d %H:%M:%S')}")
        return True
    except Exception as e:
        print(f"✗ Error saving to Supabase: {e}")
        return False

def update_local_env(access_token: str):
    """
    Update the local .env file with new access token
    """
    try:
        # Read current .env content
        env_path = '.env'
        with open(env_path, 'r') as f:
            lines = f.readlines()
        
        # Update ACCESS_TOKEN line
        updated = False
        for i, line in enumerate(lines):
            if line.startswith('ACCESS_TOKEN='):
                lines[i] = f'ACCESS_TOKEN={access_token}\n'
                updated = True
                break
        
        # If ACCESS_TOKEN line doesn't exist, add it
        if not updated:
            lines.append(f'\nACCESS_TOKEN={access_token}\n')
        
        # Write back to file
        with open(env_path, 'w') as f:
            f.writelines(lines)
        
        print(f"✓ Local .env file updated")
        return True
    except Exception as e:
        print(f"✗ Error updating .env file: {e}")
        return False

def main():
    """
    Main function to refresh Kite token
    """
    try:
        print("Starting Kite token refresh process...")
        
        # Step 1: Authenticate and get token
        access_token = authenticate_kite()
        
        # Step 2: Save to Supabase
        save_token_to_supabase(access_token)
        
        # Step 3: Update local .env file
        update_local_env(access_token)
        
        print("\n" + "="*70)
        print("✓ TOKEN REFRESH COMPLETED SUCCESSFULLY")
        print("="*70)
        print("\nNext steps:")
        print("1. The Edge Function can now fetch data using this token")
        print("2. This token is valid until 6 AM tomorrow")
        print("3. Run this script again tomorrow to refresh the token")
        print("\nTo automate this process, you can:")
        print("- Set up a cron job to run this script daily")
        print("- Or manually run it before market hours each day")
        print("="*70 + "\n")
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        return False
    
    return True

if __name__ == "__main__":
    main()

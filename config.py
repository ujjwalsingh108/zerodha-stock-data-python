"""
Configuration management for Zerodha Kite Connect API
"""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Zerodha API Configuration"""
    
    # Kite Connect API credentials
    API_KEY = os.getenv('API_KEY')
    API_SECRET = os.getenv('API_SECRET')
    
    # Login credentials
    CLIENT_ID = os.getenv('CLIENT_ID')
    PASSWORD = os.getenv('PASSWORD')
    
    # Access token (will be saved after first login)
    ACCESS_TOKEN = os.getenv('ACCESS_TOKEN')
    
    # API endpoints
    REDIRECT_URL = "http://127.0.0.1:5000"
    
    @classmethod
    def validate(cls):
        """Validate that required credentials are present"""
        if not cls.API_KEY or cls.API_KEY == 'your_api_key_here':
            raise ValueError(
                "API_KEY not configured. Please:\n"
                "1. Go to https://kite.trade/\n"
                "2. Sign up for Kite Connect\n"
                "3. Create an app to get API Key and Secret\n"
                "4. Update .env file with your credentials"
            )
        
        if not cls.API_SECRET or cls.API_SECRET == 'your_api_secret_here':
            raise ValueError(
                "API_SECRET not configured. Please update .env file"
            )
        
        return True
    
    @classmethod
    def save_access_token(cls, token):
        """Save access token to .env file"""
        cls.ACCESS_TOKEN = token
        
        # Update .env file
        env_path = '.env'
        if os.path.exists(env_path):
            with open(env_path, 'r') as f:
                lines = f.readlines()
            
            # Update or add ACCESS_TOKEN line
            token_found = False
            for i, line in enumerate(lines):
                if line.startswith('ACCESS_TOKEN='):
                    lines[i] = f'ACCESS_TOKEN={token}\n'
                    token_found = True
                    break
            
            if not token_found:
                lines.append(f'\nACCESS_TOKEN={token}\n')
            
            with open(env_path, 'w') as f:
                f.writelines(lines)
            
            print(f"Access token saved to {env_path}")

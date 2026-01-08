-- Add instrument_token column to symbols table if it doesn't exist
-- This is required for fetching historical data from Kite API

DO $$ 
BEGIN
    -- Check if instrument_token column exists, if not add it
    IF NOT EXISTS (
        SELECT 1 
        FROM information_schema.columns 
        WHERE table_name = 'symbols' 
        AND column_name = 'instrument_token'
    ) THEN
        ALTER TABLE symbols ADD COLUMN instrument_token TEXT;
        
        -- Add index for faster lookups
        CREATE INDEX idx_symbols_instrument_token ON symbols(instrument_token);
        
        -- Add comment
        COMMENT ON COLUMN symbols.instrument_token IS 'Zerodha Kite instrument token for API calls';
    END IF;
END $$;

-- Ensure symbols table has the required columns
-- symbol: Trading symbol (e.g., 'RELIANCE', 'TCS')
-- instrument_token: Kite instrument token (e.g., '738561')
-- exchange: Exchange name (e.g., 'NSE', 'BSE')
-- segment: Segment (e.g., 'NSE', 'NFO')

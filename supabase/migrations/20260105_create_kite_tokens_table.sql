-- Migration: Create kite_tokens table for storing Zerodha Kite access tokens
-- This table stores the daily access tokens required for Kite API

CREATE TABLE IF NOT EXISTS kite_tokens (
    id BIGSERIAL PRIMARY KEY,
    access_token TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    expires_at TIMESTAMPTZ NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    
    -- Add index for faster lookups
    CONSTRAINT unique_active_token UNIQUE (access_token)
);

-- Create index on created_at for faster sorting
CREATE INDEX idx_kite_tokens_created_at ON kite_tokens(created_at DESC);

-- Create index on expires_at for checking validity
CREATE INDEX idx_kite_tokens_expires_at ON kite_tokens(expires_at);

-- Add comment to table
COMMENT ON TABLE kite_tokens IS 'Stores Zerodha Kite Connect access tokens. Tokens expire at 6 AM next day.';

-- Optional: Add a function to clean up old tokens (older than 7 days)
CREATE OR REPLACE FUNCTION cleanup_old_kite_tokens()
RETURNS void AS $$
BEGIN
    DELETE FROM kite_tokens 
    WHERE created_at < NOW() - INTERVAL '7 days';
END;
$$ LANGUAGE plpgsql;

-- Optional: Create a scheduled job to run cleanup weekly (requires pg_cron extension)
SELECT cron.schedule('cleanup-old-tokens', '0 0 * * 0', 'SELECT cleanup_old_kite_tokens()');

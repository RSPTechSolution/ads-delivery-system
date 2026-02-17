-- ================================
-- SCHEMA: Core Ad Platform Tables
-- ================================

CREATE TABLE ad_impressions (
    id BIGSERIAL PRIMARY KEY,
    -- Core
    visitor_id VARCHAR(100) NOT NULL,
    campaign_id INTEGER NOT NULL,
    creative_id VARCHAR(255),
    placement_type VARCHAR(100) NOT NULL,
    -- Slot info
    slot_position VARCHAR(50) NOT NULL, -- top | mid | right | footer
    -- Device
    device_size VARCHAR(50) NOT NULL, -- mobile | tablet | desktop
    -- Context
    context_id TEXT,
    platform VARCHAR(50),
    -- Rendering
    render_status VARCHAR(50) NOT NULL DEFAULT 'success', -- success | failed | empty | timeout
    display_time_ms INTEGER, -- time visible in ms
    -- Debug / QA
    snapshot_url TEXT, -- S3 or file URL
    -- Delivery metadata
    repeat_override BOOLEAN DEFAULT FALSE,
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE TABLE ad_clicks (
    id BIGSERIAL PRIMARY KEY,
    visitor_id VARCHAR(100) NOT NULL,
    campaign_id INTEGER NOT NULL,
    creative_id VARCHAR(255),
    slot_position VARCHAR(50),
    device_size VARCHAR(50),
    context_id TEXT,
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE TABLE users (
  id SERIAL PRIMARY KEY,
  email TEXT UNIQUE NOT NULL,
  password_hash TEXT NOT NULL,
  role TEXT CHECK (role IN ('admin', 'advertiser')) NOT NULL,
  created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE sync_history (
    id SERIAL PRIMARY KEY,
    started_at TIMESTAMP NOT NULL,
    completed_at TIMESTAMP,
    duration_seconds NUMERIC(10,2),
    status VARCHAR(20) NOT NULL,  -- success | failed | running
    total_line_items INTEGER DEFAULT 0,
    placement_breakdown JSONB,
    redis_keys_created INTEGER DEFAULT 0,
    target_indexes_created INTEGER DEFAULT 0,
    error_message TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_impressions_campaign ON ad_impressions(campaign_id);
CREATE INDEX idx_impressions_timestamp ON ad_impressions(timestamp DESC);
CREATE INDEX idx_impressions_device ON ad_impressions(device_size);
CREATE INDEX idx_impressions_render_status ON ad_impressions(render_status);
CREATE INDEX idx_impressions_slot ON ad_impressions(slot_position);
CREATE INDEX idx_sync_history_status ON sync_history(status);
CREATE INDEX idx_sync_history_started_at ON sync_history(started_at DESC);
CREATE INDEX idx_clicks_campaign ON ad_clicks(campaign_id);
CREATE INDEX idx_clicks_timestamp ON ad_clicks(timestamp DESC);
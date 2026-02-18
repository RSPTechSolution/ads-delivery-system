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

CREATE TABLE sync_line_items_tmp (
    id BIGSERIAL PRIMARY KEY,
    title TEXT,
    sync_id INTEGER REFERENCES sync_history(id),

    line_item_id INTEGER,
    placement_type TEXT,

    company_id INTEGER,
    creative_id TEXT,
    media_url TEXT,
    redirect_url TEXT,
    video_wrapper TEXT,

    active BOOLEAN,
    start_ts BIGINT,
    end_ts BIGINT,

    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE sync_line_item_targets_tmp (
    id BIGSERIAL PRIMARY KEY,
    sync_id INTEGER REFERENCES sync_history(id),

    line_item_id INTEGER,
    index_type TEXT,  -- topic, product_type, product_group, tag, about, leaderboard, geo_include, geo_exclude
    value TEXT,

    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE sync_debug_log (
    id BIGSERIAL PRIMARY KEY,
    sync_id INTEGER REFERENCES sync_history(id),
    level TEXT,
    step TEXT,
    message TEXT,
    payload JSONB,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE sync_raw_payload (
    id BIGSERIAL PRIMARY KEY,
    sync_id INTEGER REFERENCES sync_history(id),
    raw_json JSONB,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE campaign_sort_order (
    placement_type TEXT NOT NULL,
    line_item_id INTEGER NOT NULL,
    sort_order INTEGER NOT NULL,
    updated_at TIMESTAMP DEFAULT NOW(),
    PRIMARY KEY (placement_type, line_item_id)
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
-- ================================
-- SCHEMA: Core Ad Platform Tables
-- ================================

CREATE TABLE advertisers (
  id SERIAL PRIMARY KEY,
  name TEXT NOT NULL,
  status TEXT CHECK (status IN ('active', 'paused')) NOT NULL,
  created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE campaigns (
  id SERIAL PRIMARY KEY,
  advertiser_id INTEGER REFERENCES advertisers(id),
  name TEXT NOT NULL,
  placement_type TEXT CHECK (
    placement_type IN ('leaderboard','bigbox','superbigbox')
  ),
  redirect_url TEXT NOT NULL,
  target_share NUMERIC(5,2) NOT NULL,
  status TEXT CHECK (status IN ('active','paused')),
  start_date DATE,
  end_date DATE,
  created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE creatives (
  id SERIAL PRIMARY KEY,
  campaign_id INTEGER REFERENCES campaigns(id),
  media_url TEXT NOT NULL,
  status TEXT CHECK (status IN ('active','paused')),
  created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE ad_impressions (
  id BIGSERIAL PRIMARY KEY,
  timestamp TIMESTAMP DEFAULT NOW(),
  visitor_id_hash TEXT,
  campaign_id INTEGER,
  creative_id INTEGER,
  placement_type TEXT,
  context_id TEXT,
  platform TEXT,
  repeat_override BOOLEAN DEFAULT FALSE
);

CREATE TABLE ad_clicks (
  id BIGSERIAL PRIMARY KEY,
  timestamp TIMESTAMP DEFAULT NOW(),
  visitor_id_hash TEXT,
  campaign_id INTEGER,
  creative_id INTEGER,
  context_id TEXT
);

CREATE TABLE campaign_focus_areas (
  campaign_id INTEGER REFERENCES campaigns(id),
  focus_area TEXT
);

CREATE TABLE campaign_capabilities (
  campaign_id INTEGER REFERENCES campaigns(id),
  capability TEXT
);

CREATE TABLE users (
  id SERIAL PRIMARY KEY,
  email TEXT UNIQUE NOT NULL,
  password_hash TEXT NOT NULL,
  role TEXT CHECK (role IN ('admin', 'advertiser')) NOT NULL,
  advertiser_id INTEGER REFERENCES advertisers(id),
  created_at TIMESTAMP DEFAULT now()
);

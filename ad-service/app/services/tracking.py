import uuid
import json
from ..core.database import get_db, redis_client

# --------------------
# Context & Tracking
# --------------------

def build_context_id(
    placement_type: str,
    platform: str,
    focus_area: str,
    capability: str | None
) -> str:
    cap = capability if capability else "none"
    return f"{placement_type}|{platform}|{focus_area}|{cap}"

def create_click_token(
    campaign_id: int,
    creative_id: int,
    context_id: str,
    visitor_id: str,
    redirect_url: str
) -> str:
    token = uuid.uuid4().hex

    key = f"adclick:{token}"
    value = {
        "campaign_id": campaign_id,
        "creative_id": creative_id,
        "context_id": context_id,
        "visitor_id": visitor_id,
        "redirect_url": redirect_url
    }

    redis_client.setex(
        key,
        600,  # 10 minutes
        json.dumps(value)
    )

    return token

def log_impression(
    visitor_id: str,
    campaign_id: int,
    creative_id: int,
    placement_type: str,
    context_id: str,
    platform: str,
    repeat_override: bool
):
    # 1. Redis Counters (Real-time Pacing)
    # We need to know "window_start" to increment the correct counter?
    # Actually, for pacing, we often just need "recent" or "all time" depending on strategy.
    # The selection logic uses a time window (7 days or 30 days).
    # To support that efficienty in Redis without massive keys, we can use:
    # - A simplistic approach: Increment a "total" counter and maybe expire it?
    # - Better: Increment a counter for the current "day" or "hour", and sum them up?
    # - Even simpler matching the SQL logic: The SQL counts `timestamp >= window_start`.
    # Let's use a sorted set `ZADD` with timestamp as score? 
    # NO, that's too much memory for high volume.
    # CONSTANT TIME approach:
    # Use bucketed counters: `pp:stats:campaign:{id}:{placement}:YYYYMMDD`
    # When reading, we sum up the keys for the days in the window.
    
    from datetime import datetime
    today = datetime.utcnow().strftime("%Y%m%d")
    
    # Increment Campaign Counter
    redis_client.incr(f"pp:stats:campaign:{campaign_id}:{placement_type}:{today}")
    
    # Increment Total Counter for Placement (for fair share calc)
    redis_client.incr(f"pp:stats:total:{placement_type}:{today}")

    # 2. SQL Logging (Async / Analysis)
    conn = get_db()
    cur = conn.cursor()

    cur.execute(
        """
        INSERT INTO ad_impressions (
            visitor_id_hash,
            campaign_id,
            creative_id,
            placement_type,
            context_id,
            platform,
            repeat_override
        ) VALUES (%s, %s, %s, %s, %s, %s, %s)
        """,
        (
            visitor_id,
            campaign_id,
            creative_id,
            placement_type,
            context_id,
            platform,
            repeat_override
        )
    )

    conn.commit()
    cur.close()
    conn.close()

def log_click(
    visitor_id: str,
    campaign_id: int,
    creative_id: int,
    context_id: str
):
    conn = get_db()
    cur = conn.cursor()

    cur.execute(
        """
        INSERT INTO ad_clicks (
            visitor_id_hash,
            campaign_id,
            creative_id,
            context_id
        ) VALUES (%s, %s, %s, %s)
        """,
        (
            visitor_id,
            campaign_id,
            creative_id,
            context_id
        )
    )

    conn.commit()
    cur.close()
    conn.close()

# --------------------
# System Telemetry
# --------------------

def track_latency(endpoint: str, duration_ms: float):
    """
    Logs latency to a Redis list for P99 calculation.
    We'll keep the last 1000 samples per endpoint.
    """
    key = f"stats:latency:{endpoint}"
    pipe = redis_client.pipeline()
    pipe.lpush(key, duration_ms)
    pipe.ltrim(key, 0, 999) # Keep only last 1000
    pipe.execute()

def track_rejection(reason: str):
    """
    Increments a counter for why an ad was not returned.
    """
    # Use valid redis key for hash
    redis_client.hincrby("stats:rejections", reason, 1)

def track_request_outcome(placement_type: str, is_empty: bool):
    """
    Tracks total requests vs empty responses for "Empty Slot Rate"
    """
    pipe = redis_client.pipeline()
    pipe.incr(f"stats:requests:{placement_type}:total")
    if is_empty:
         pipe.incr(f"stats:requests:{placement_type}:empty")
    pipe.execute()

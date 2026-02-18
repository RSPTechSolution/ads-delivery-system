import uuid
import json
from ..core.database import get_db, redis_client
from ..core.logger import get_logger

logger = get_logger("ad-tracking")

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
    repeat_override: bool,
    slot_position: str,
    device_size: str,
    render_status: str = "success",
    display_time_ms: int | None = None,
    snapshot_url: str | None = None
):
    """
    Production-safe impression logging.
    This must NEVER break ad delivery.
    """

    try:
        conn = get_db()
        cur = conn.cursor()

        cur.execute(
            """
            INSERT INTO ad_impressions (
                visitor_id,
                campaign_id,
                creative_id,
                placement_type,
                slot_position,
                device_size,
                context_id,
                platform,
                render_status,
                display_time_ms,
                snapshot_url,
                repeat_override
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (
                visitor_id,
                campaign_id,
                creative_id,
                placement_type,
                slot_position,
                device_size,
                context_id,
                platform,
                render_status,
                display_time_ms,
                snapshot_url,
                repeat_override
            )
        )

        conn.commit()
        cur.close()
        conn.close()

    except Exception as e:
        logger.error(f"Impression logging failed: {e}")


def log_click(
    visitor_id: str,
    campaign_id: int,
    creative_id: int,
    context_id: str,
    slot_position: str,
    device_size: str
):
    try:
        conn = get_db()
        cur = conn.cursor()

        cur.execute(
            """
            INSERT INTO ad_clicks (
                visitor_id,
                campaign_id,
                creative_id,
                slot_position,
                device_size,
                context_id
            )
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (
                visitor_id,
                campaign_id,
                creative_id,
                slot_position,
                device_size,
                context_id
            )
        )

        conn.commit()
        cur.close()
        conn.close()

    except Exception as e:
        logger.error(f"Click logging failed: {e}")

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

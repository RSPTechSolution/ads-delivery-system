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

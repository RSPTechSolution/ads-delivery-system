import time
from ..core.database import redis_client
from ..core.logger import get_logger

logger = get_logger("ad-frequency")

# =========================================================
# CONFIGURABLE LIMITS
# =========================================================

CREATIVE_MAX_COUNT = 6
CREATIVE_MIN_INTERVAL = 600        # 10 minutes

CAMPAIGN_MAX_COUNT = 3
CAMPAIGN_MIN_INTERVAL = 180        # 3 minutes

MEMORY_SIZE = 30
MEMORY_TTL = 21600                 # 6 hours


# =========================================================
# REDIS MEMORY FETCH
# =========================================================

def get_recent_ads(visitor_id: str, placement_type: str):
    key = f"admem:{placement_type}:{visitor_id}"
    try:
        return redis_client.lrange(key, 0, MEMORY_SIZE - 1)
    except Exception as e:
        logger.error(f"Redis read error (cooldown): {e}")
        return []


# =========================================================
# SAFE ENTRY PARSER
# =========================================================

def parse_entry(entry: str):
    """
    Entry format:
    timestamp|campaign_id|creative_id
    """
    try:
        if isinstance(entry, bytes):
            entry = entry.decode()

        parts = entry.split("|")
        if len(parts) != 3:
            return None

        ts, campaign_id, creative_id = parts

        return int(ts), int(campaign_id), creative_id

    except Exception:
        # corrupted entry — ignore safely
        return None


# =========================================================
# CREATIVE COOLDOWN
# =========================================================

def violates_creative_cooldown(creative_id: str, recent_entries: list) -> bool:

    now = int(time.time())
    count = 0

    for entry in recent_entries:
        parsed = parse_entry(entry)
        if not parsed:
            continue

        ts, _, cr_id = parsed

        if cr_id == str(creative_id):
            count += 1

            if count >= CREATIVE_MAX_COUNT:
                return True

            if now - ts < CREATIVE_MIN_INTERVAL:
                return True

    return False


# =========================================================
# CAMPAIGN COOLDOWN
# =========================================================

def violates_campaign_cooldown(campaign_id: int, recent_entries: list) -> bool:

    now = int(time.time())
    count = 0

    for entry in recent_entries:
        parsed = parse_entry(entry)
        if not parsed:
            continue

        ts, camp_id, _ = parsed

        if camp_id == int(campaign_id):
            count += 1

            if count >= CAMPAIGN_MAX_COUNT:
                return True

            if now - ts < CAMPAIGN_MIN_INTERVAL:
                return True

    return False


# =========================================================
# APPLY COOLDOWNS
# =========================================================

def apply_cooldowns(
    candidates,
    visitor_id: str,
    placement_type: str,
    request_seen_creatives: set,
    request_seen_campaigns: set
):

    recent = get_recent_ads(visitor_id, placement_type)
    filtered = []

    for c in candidates:

        creative_id = str(c["creative_id"])
        campaign_id = int(c["campaign_id"])

        # HARD page rules
        if creative_id in request_seen_creatives:
            continue

        if campaign_id in request_seen_campaigns:
            continue

        # SOFT Redis cooldowns
        if violates_creative_cooldown(creative_id, recent):
            continue

        if violates_campaign_cooldown(campaign_id, recent):
            continue

        filtered.append(c)

    return filtered


# =========================================================
# WRITE MEMORY (PIPELINED)
# =========================================================

def write_ad_memory(visitor_id: str, placement_type: str, campaign_id: int, creative_id: str):

    key = f"admem:{placement_type}:{visitor_id}"
    entry = f"{int(time.time())}|{campaign_id}|{creative_id}"

    try:
        pipe = redis_client.pipeline()
        pipe.lpush(key, entry)
        pipe.ltrim(key, 0, MEMORY_SIZE - 1)
        pipe.expire(key, MEMORY_TTL)
        pipe.execute()
    except Exception as e:
        logger.error(f"Redis write error (cooldown): {e}")

import time
from ..core.database import redis_client

# --------------------
# Redis Frequency Control (Step 4)
# --------------------

def get_recent_ads(visitor_id: str, placement_type: str):
    key = f"admem:{placement_type}:{visitor_id}"
    return redis_client.lrange(key, 0, 29)

def parse_entry(entry: str):
    ts, campaign_id, creative_id = entry.split("|")
    return int(ts), int(campaign_id), int(creative_id)

def violates_creative_cooldown(creative_id: int, recent_entries: list) -> bool:
    now = int(time.time())
    count = 0

    for entry in recent_entries:
        ts, _, cr_id = parse_entry(entry)
        if cr_id == creative_id:
            count += 1
            if count >= 6 or now - ts < 600:
                return True
    return False

def violates_campaign_cooldown(campaign_id: int, recent_entries: list) -> bool:
    now = int(time.time())
    count = 0

    for entry in recent_entries:
        ts, camp_id, _ = parse_entry(entry)
        if camp_id == campaign_id:
            count += 1
            if count >= 3 or now - ts < 180:
                return True
    return False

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
        # HARD page rules
        if c["creative_id"] in request_seen_creatives:
            continue
        if c["campaign_id"] in request_seen_campaigns:
            continue

        # Redis cooldowns (soft)
        if violates_creative_cooldown(c["creative_id"], recent):
            continue
        if violates_campaign_cooldown(c["campaign_id"], recent):
            continue

        filtered.append(c)

    return filtered

def write_ad_memory(visitor_id: str, placement_type: str, campaign_id: int, creative_id: int):
    key = f"admem:{placement_type}:{visitor_id}"
    entry = f"{int(time.time())}|{campaign_id}|{creative_id}"

    redis_client.lpush(key, entry)
    redis_client.ltrim(key, 0, 29)
    redis_client.expire(key, 21600)

import random
import json
from ..core.database import redis_client
from datetime import datetime, timedelta


# --------------------
# Share & Pacing (Step 3)
# --------------------

def get_window_dates(placement_type: str):
    """
    Returns a list of YYYYMMDD strings for the relevant window.
    Leaderboard: 7 days
    Others: 30 days
    """
    now = datetime.utcnow()
    days = 7 if placement_type == "leaderboard" else 30
    
    dates = []
    for i in range(days):
        d = now - timedelta(days=i)
        dates.append(d.strftime("%Y%m%d"))
    return dates

def get_total_impressions(placement_type: str) -> int:
    dates = get_window_dates(placement_type)
    keys = [f"pp:stats:total:{placement_type}:{d}" for d in dates]
    
    # MGET to fetch all days at once
    values = redis_client.mget(keys)
    total = sum(int(v) for v in values if v)
    return total

def get_campaign_impressions(campaign_id: int, placement_type: str, window_start: datetime) -> int:
    # Note: window_start argument is kept for signature compatibility but ignored 
    # in favor of the standardized window logic in get_window_dates matching get_total_impressions
    dates = get_window_dates(placement_type)
    keys = [f"pp:stats:campaign:{campaign_id}:{placement_type}:{d}" for d in dates]
    
    values = redis_client.mget(keys)
    count = sum(int(v) for v in values if v)
    return count

def fetch_eligible_campaigns(placement_type: str):
    # 1. Get all campaign IDs for this placement
    campaign_ids = redis_client.smembers(f"pp:idx:placement:{placement_type}")
    if not campaign_ids:
        return []

    # 2. Fetch target_share for each
    # We could pipeline this or use MGET if we had a single hash for all shares, 
    # but shares are in individual campaign meta hashes.
    # Pipeline is best here.
    pipeline = redis_client.pipeline()
    decoded_ids = []
    
    for cid in campaign_ids:
        cid_str = str(cid) # redis returns bytes/strings
        decoded_ids.append(int(cid_str))
        pipeline.hget(f"pp:campaign:{cid_str}:meta", "target_share")
        
    shares = pipeline.execute()
    
    results = []
    for cid, share in zip(decoded_ids, shares):
        if share is not None:
             results.append((cid, float(share)))
             
    return results

def campaign_matches_focus(campaign_id: int, focus_area: str) -> bool:
    return redis_client.sismember(f"pp:campaign:{campaign_id}:focus", focus_area)

def campaign_matches_capability(campaign_id: int, capability: str) -> bool:
    return redis_client.sismember(f"pp:campaign:{campaign_id}:caps", capability)

def apply_context_priority(campaign_ids, focus_area, capability):
    preferred = []
    fallback = []

    for cid in campaign_ids:
        focus_match = (
            focus_area and campaign_matches_focus(cid, focus_area)
        )
        capability_match = (
            capability and campaign_matches_capability(cid, capability)
        )

        if focus_match or capability_match:
            preferred.append(cid)
        else:
            fallback.append(cid)

    return preferred if preferred else fallback


def get_window_start(placement_type):
    now = datetime.utcnow()

    if placement_type == "leaderboard":
        return now - timedelta(days=7)
    else:
        return now - timedelta(days=30)

def pick_campaign_by_share(
    campaigns,
    placement_type: str,
    focus_area: str,
    capability: str | None
) -> int:

    if not campaigns:
        return None

    total = get_total_impressions(placement_type)

    if total == 0:
        return random.choice(campaigns)[0]

    window_start = get_window_start(placement_type)

    deficits = []
    max_deficit = None

    for campaign_id, db_target_share in campaigns:

        actual = get_campaign_impressions(
            campaign_id,
            placement_type,
            window_start
        )

        if placement_type == "leaderboard":
            target_share = 100.0 / len(campaigns)
        else:
            target_share = db_target_share

        expected = total * (target_share / 100.0)
        deficit = expected - actual

        deficits.append((campaign_id, deficit))

        if max_deficit is None or deficit > max_deficit:
            max_deficit = deficit

    most_owed = [
        cid for cid, d in deficits
        if abs(d - max_deficit) < 0.0001
    ]

    # Context preference inside most-owed
    context_matched = [
        cid for cid in most_owed
        if (
            (focus_area and campaign_matches_focus(cid, focus_area)) or
            (capability and campaign_matches_capability(cid, capability))
        )
    ]

    return random.choice(context_matched or most_owed)



# --------------------
# Creatives
# --------------------

def fetch_creatives_for_campaign(campaign_id: int):
    # Get list of JSON strings from Redis
    raw_creatives = redis_client.lrange(f"pp:campaign:{campaign_id}:creatives", 0, -1)
    
    creatives = []
    for rc in raw_creatives:
        c = json.loads(rc)
        creatives.append(c)
        
    return creatives

def build_candidates(campaign_id: int):
    creatives = fetch_creatives_for_campaign(campaign_id)
    campaign_redirect_url = get_campaign_redirect_url(campaign_id)
    return [
        {
            "campaign_id": campaign_id,
            "creative_id": c["creative_id"],
            "media_url": c["media_url"],
            "redirect_url": campaign_redirect_url,
            "repeat_override": False
        }
        for c in creatives
    ]

def get_campaign_redirect_url(campaign_id: int):
    url = redis_client.hget(f"pp:campaign:{campaign_id}:meta", "redirect_url")
    return url if url else "/"

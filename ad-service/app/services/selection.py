import random
from ..core.database import get_db
from datetime import datetime, timedelta


# --------------------
# Share & Pacing (Step 3)
# --------------------

def get_total_impressions(placement_type: str) -> int:
    conn = get_db()
    cur = conn.cursor()

    cur.execute(
        "SELECT COUNT(*) FROM ad_impressions WHERE placement_type = %s AND timestamp >= %s",
        (placement_type, get_window_start(placement_type))
    )

    total = cur.fetchone()[0]
    cur.close()
    conn.close()
    return total

def get_campaign_impressions(campaign_id: int, placement_type: str, window_start: datetime) -> int:
    conn = get_db()
    cur = conn.cursor()

    cur.execute(
        """
        SELECT COUNT(*)
        FROM ad_impressions
        WHERE campaign_id = %s
          AND placement_type = %s
          AND timestamp >= %s
        """,
        (campaign_id, placement_type, window_start)
    )

    count = cur.fetchone()[0]
    cur.close()
    conn.close()
    return count

def fetch_eligible_campaigns(placement_type: str):
    conn = get_db()
    cur = conn.cursor()

    cur.execute(
        """
        SELECT id, target_share
        FROM campaigns
        WHERE status = 'active'
          AND placement_type = %s
        """,
        (placement_type,)
    )

    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows

def campaign_matches_focus(campaign_id: int, focus_area: str) -> bool:
    conn = get_db()
    cur = conn.cursor()

    cur.execute(
        """
        SELECT 1
        FROM campaign_focus_areas
        WHERE campaign_id = %s
          AND focus_area = %s
        """,
        (campaign_id, focus_area)
    )

    match = cur.fetchone() is not None
    cur.close()
    conn.close()
    return match

def campaign_matches_capability(campaign_id: int, capability: str) -> bool:
    conn = get_db()
    cur = conn.cursor()

    cur.execute(
        """
        SELECT 1
        FROM campaign_capabilities
        WHERE campaign_id = %s
          AND capability = %s
        """,
        (campaign_id, capability)
    )

    match = cur.fetchone() is not None
    cur.close()
    conn.close()
    return match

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
    conn = get_db()
    cur = conn.cursor()

    cur.execute(
        """
        SELECT id, media_url
        FROM creatives
        WHERE campaign_id = %s
          AND status = 'active'
        """,
        (campaign_id,)
    )

    rows = cur.fetchall()
    cur.close()
    conn.close()

    return [
        {"creative_id": r[0], "media_url": r[1]}
        for r in rows
    ]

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
    conn = get_db()
    cur = conn.cursor()

    cur.execute(
        "SELECT redirect_url FROM campaigns WHERE id = %s",
        (campaign_id,)
    )

    row = cur.fetchone()
    cur.close()
    conn.close()

    return row[0] if row else "/"

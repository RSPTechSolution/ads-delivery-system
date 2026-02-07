import random
from ..core.database import get_db

# --------------------
# Share & Pacing (Step 3)
# --------------------

def get_total_impressions(placement_type: str) -> int:
    conn = get_db()
    cur = conn.cursor()

    cur.execute(
        "SELECT COUNT(*) FROM ad_impressions WHERE placement_type = %s",
        (placement_type,)
    )

    total = cur.fetchone()[0]
    cur.close()
    conn.close()
    return total

def get_campaign_impressions(campaign_id: int, placement_type: str) -> int:
    conn = get_db()
    cur = conn.cursor()

    cur.execute(
        """
        SELECT COUNT(*)
        FROM ad_impressions
        WHERE campaign_id = %s
          AND placement_type = %s
        """,
        (campaign_id, placement_type)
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


def pick_campaign_by_share(
    campaigns,
    placement_type: str,
    focus_area: str,
    capability: str | None
) -> int:
    total = get_total_impressions(placement_type)

    # Startup case
    if total == 0:
        return random.choice(campaigns)[0]

    deficits = []
    max_deficit = None

    for campaign_id, target_share in campaigns:
        actual = get_campaign_impressions(campaign_id, placement_type)
        expected = total * (target_share / 100)
        deficit = expected - actual

        deficits.append((campaign_id, deficit))

        if max_deficit is None or deficit > max_deficit:
            max_deficit = deficit

    # 1️⃣ campaigns that are MOST owed
    most_owed = [
        cid for cid, d in deficits if d == max_deficit
    ]

    # 2️⃣ context preference INSIDE most-owed set
    context_matched = []

    for cid in most_owed:
        if (
            (focus_area and campaign_matches_focus(cid, focus_area)) or
            (capability and campaign_matches_capability(cid, capability))
        ):
            context_matched.append(cid)

    # 3️⃣ final pick
    if context_matched:
        return random.choice(context_matched)

    return random.choice(most_owed)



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
    return [
        {
            "campaign_id": campaign_id,
            "creative_id": c["creative_id"],
            "media_url": c["media_url"],
            "repeat_override": False
        }
        for c in creatives
    ]

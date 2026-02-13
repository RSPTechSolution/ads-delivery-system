from ..core.database import get_db, redis_client
import json

def sync_all_active_campaigns():
    conn = get_db()
    cur = conn.cursor()

    # 1. Get all active campaigns from DB
    cur.execute("""
        SELECT id
        FROM campaigns
        WHERE status = 'active'
    """)
    active_ids = {row[0] for row in cur.fetchall()}

    # 2. Get all campaigns currently in Redis (from all placement indexes)
    # We need to clean up any campaign that is in Redis but NOT in active_ids
    # For simplicity in this step, we can just iterate the active ones to sync them.
    # To handle "Remove stale entries", we should ideally track what's in Redis.
    # A simple way involves checking all placement keys.
    
    # For now, let's focus on syncing the active ones. 
    # The requirement says "On startup: Fetch all active campaigns... Remove stale entries".
    # Implementing "Remove stale entries" globally might require knowing what WAS there. 
    # We can iterate all "pp:idx:placement:*" keys to find all campaign IDs in Redis.
    
    redis_campaign_ids = set()
    for key in redis_client.keys("pp:idx:placement:*"):
        redis_campaign_ids.update(
            int(cid) for cid in redis_client.smembers(key)
        )
    
    # Identify stale campaigns (in Redis but not active in DB)
    stale_ids = redis_campaign_ids - active_ids
    
    for cid in stale_ids:
        remove_campaign_from_redis(cid)

    # Sync all active
    for cid in active_ids:
        sync_campaign_to_redis(cid)

    cur.close()
    conn.close()

def remove_campaign_from_redis(campaign_id):
    # 1. Find which placement it belonged to (to remove from index)
    # We can try to read the meta key to find placement, or just scan all indexes.
    # Reading meta is faster if it exists.
    meta_key = f"pp:campaign:{campaign_id}:meta"
    placement_type = redis_client.hget(meta_key, "placement_type")
    
    if placement_type:
        redis_client.srem(f"pp:idx:placement:{placement_type}", campaign_id)
    else:
        # Fallback: remove from all known placement indexes just in case
        for key in redis_client.keys("pp:idx:placement:*"):
            redis_client.srem(key, campaign_id)

    # 2. Delete campaign keys
    redis_client.delete(f"pp:campaign:{campaign_id}:meta")
    redis_client.delete(f"pp:campaign:{campaign_id}:creatives")
    redis_client.delete(f"pp:campaign:{campaign_id}:focus")
    redis_client.delete(f"pp:campaign:{campaign_id}:caps")


def sync_campaign_to_redis(campaign_id):
    conn = get_db()
    cur = conn.cursor()

    # --- Campaign Meta ---
    cur.execute("""
        SELECT id, placement_type, start_date, end_date,
               target_share, redirect_url, status
        FROM campaigns
        WHERE id = %s
    """, (campaign_id,))

    campaign = cur.fetchone()
    if not campaign:
        # If not found in DB, ensure removal
        remove_campaign_from_redis(campaign_id)
        return

    # If status is paused/inactive, remove from Redis
    if campaign[6] != 'active':
        remove_campaign_from_redis(campaign_id)
        return

    # Update Meta
    redis_client.hset(
        f"pp:campaign:{campaign_id}:meta",
        mapping={
            "placement_type": campaign[1],
            "start_date": str(campaign[2]) if campaign[2] else "",
            "end_date": str(campaign[3]) if campaign[3] else "",
            "target_share": float(campaign[4]) if campaign[4] else 0.0,
            "redirect_url": campaign[5] or "",
            "status": campaign[6]
        }
    )

    # --- Creatives ---
    cur.execute("""
        SELECT id, media_url
        FROM creatives
        WHERE campaign_id = %s
        AND status = 'active'
    """, (campaign_id,))
    
    creatives = cur.fetchall()
    
    # Overwrite creatives list
    key_creatives = f"pp:campaign:{campaign_id}:creatives"
    redis_client.delete(key_creatives)
    
    for cr in creatives:
        redis_client.rpush(
            key_creatives,
            json.dumps({
                "creative_id": cr[0],
                "media_url": cr[1]
            })
        )

    # --- Focus Areas ---
    cur.execute("SELECT focus_area FROM campaign_focus_areas WHERE campaign_id = %s", (campaign_id,))
    focus_areas = [r[0] for r in cur.fetchall()]
    
    key_focus = f"pp:campaign:{campaign_id}:focus"
    redis_client.delete(key_focus)
    if focus_areas:
        redis_client.sadd(key_focus, *focus_areas)

    # --- Capabilities ---
    cur.execute("SELECT capability FROM campaign_capabilities WHERE campaign_id = %s", (campaign_id,))
    caps = [r[0] for r in cur.fetchall()]
    
    key_caps = f"pp:campaign:{campaign_id}:caps"
    redis_client.delete(key_caps)
    if caps:
        redis_client.sadd(key_caps, *caps)

    # --- Update Index ---
    # Add to the correct placement index
    redis_client.sadd(
        f"pp:idx:placement:{campaign[1]}",
        campaign_id
    )

    cur.close()
    conn.close()

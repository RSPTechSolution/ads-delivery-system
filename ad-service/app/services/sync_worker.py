from ..core.database import get_db, redis_client
import json

def sync_all_active_campaigns():
    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
        SELECT id
        FROM campaigns
        WHERE status = 'active'
    """)

    campaign_ids = [row[0] for row in cur.fetchall()]

    cur.close()
    conn.close()

    for campaign_id in campaign_ids:
        sync_campaign_to_redis(campaign_id)

def sync_campaign_to_redis(campaign_id):
    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
        SELECT id, placement_type, start_date, end_date,
               target_share, redirect_url, status
        FROM campaigns
        WHERE id = %s
    """, (campaign_id,))

    campaign = cur.fetchone()
    if not campaign:
        return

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

    cur.execute("""
        SELECT id, media_url
        FROM creatives
        WHERE campaign_id = %s
        AND status = 'active'
    """, (campaign_id,))

    creatives = cur.fetchall()

    redis_client.delete(f"pp:campaign:{campaign_id}:creatives")

    for cr in creatives:
        redis_client.rpush(
            f"pp:campaign:{campaign_id}:creatives",
            json.dumps({
                "creative_id": cr[0],
                "media_url": cr[1]
            })
        )

    redis_client.sadd(
        f"pp:idx:placement:{campaign[1]}",
        campaign_id
    )

    cur.close()
    conn.close()

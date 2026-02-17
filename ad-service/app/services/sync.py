import requests
import time
import traceback
from collections import defaultdict
from ..core.database import redis_client, get_db
from ..core.logger import get_logger
import json
from datetime import datetime
import os
from requests.auth import HTTPBasicAuth

logger = get_logger("ad-sync")

DRUPAL_EXPORT_URL = "https://stage.potatopro.com/ad-sync/full-export"

NGINX_USER = os.getenv("NGINX_USER")
NGINX_PASS = os.getenv("NGINX_PASS")

TMP_PREFIX = "pp_tmp:"
LIVE_PREFIX = "pp:"


def run_full_sync():

    start_time = time.time()
    logger.info("Starting full ad sync...")

    sync_id = create_sync_record()

    stats = {
        "total_line_items": 0,
        "placement_counts": defaultdict(int),
        "target_indexes_created": 0,
        "redis_keys_created": 0,
    }

    try:
        response = requests.get(    
            DRUPAL_EXPORT_URL,
            auth=HTTPBasicAuth(NGINX_USER, NGINX_PASS),
            timeout=60
        )
        response.raise_for_status()

        data = response.json()
        line_items = data.get("line_items", [])
        stats["total_line_items"] = len(line_items)

        clear_tmp_namespace()
        build_redis_structure(line_items, stats)
        promote_tmp_to_live(stats)

        duration = round(time.time() - start_time, 2)

        finalize_sync_record(
            sync_id,
            status="success",
            stats=stats,
            duration=duration
        )

        logger.info("Sync completed successfully.")

        return {
            "status": "success",
            "duration_sec": duration
        }

    except Exception as e:

        duration = round(time.time() - start_time, 2)

        logger.error("Sync failed")
        logger.error(str(e))

        finalize_sync_record(
            sync_id,
            status="failed",
            stats=stats,
            duration=duration,
            error=str(e)
        )

        return {
            "status": "failed",
            "error": str(e)
        }



# --------------------------------------------------------
# CLEAR TMP KEYS
# --------------------------------------------------------

def clear_tmp_namespace():
    for key in redis_client.scan_iter(f"{TMP_PREFIX}*"):
        redis_client.delete(key)


# --------------------------------------------------------
# BUILD REDIS STRUCTURE
# --------------------------------------------------------

def build_redis_structure(line_items, stats):

    for item in line_items:

        line_id = item["id"]
        placement = item["placement_type"]["label"]

        stats["placement_counts"][placement] += 1

        # Placement list
        redis_client.rpush(
            f"{TMP_PREFIX}idx:placement:{placement}",
            line_id
        )
        stats["redis_keys_created"] += 1

        # Metadata
        redis_client.hset(
            f"{TMP_PREFIX}lineitem:{line_id}:meta",
            mapping={
                "company_id": item["company_id"] or "",
                "creative_id": item["creative_id"] or "",
                "media_url": item["media_url"] or "",
                "redirect_url": item["redirect_url"] or "",
                "video_wrapper": item["video_wrapper"] or "",
                "active": int(item["active"]),
                "start_ts": item["start_ts"] or "",
                "end_ts": item["end_ts"] or "",
                "placement_type": placement,
            }
        )
        stats["redis_keys_created"] += 1

        # Targeting sets
        add_to_index("topic", item["topics"], line_id, stats)
        add_to_index("product_type", item["product_types"], line_id, stats)
        add_to_index("product_group", item["product_groups"], line_id, stats)
        add_to_index("about", item["about"], line_id, stats)
        add_to_index("tag", item["tags"], line_id, stats)
        add_to_index("leaderboard", item["leaderboard_targeting"], line_id, stats)
        add_to_index("geo", item["geo_include"], line_id, stats)

        # Delivery counter
        redis_client.set(
            f"{TMP_PREFIX}delivery:{placement}:{line_id}",
            0
        )
        stats["redis_keys_created"] += 1


# --------------------------------------------------------
# ADD TO INDEX
# --------------------------------------------------------

def add_to_index(index_name, values, line_id, stats):

    if not values:
        return

    for val in values:
        redis_client.sadd(
            f"{TMP_PREFIX}idx:{index_name}:{val}",
            line_id
        )
        stats["target_indexes_created"] += 1


# --------------------------------------------------------
# ATOMIC PROMOTION
# --------------------------------------------------------

def promote_tmp_to_live(stats):

    # 1️⃣ Delete only live keys
    for key in redis_client.scan_iter("pp:*"):
        redis_client.delete(key)

    # 2️⃣ Rename tmp → live
    for key in redis_client.scan_iter("pp_tmp:*"):
        live_key = key.replace("pp_tmp:", "pp:", 1)
        redis_client.rename(key, live_key)


def create_sync_record():
    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO sync_history (started_at, status)
        VALUES (NOW(), 'running')
        RETURNING id;
    """)

    sync_id = cur.fetchone()[0]
    conn.commit()

    cur.close()
    conn.close()

    return sync_id

def finalize_sync_record(sync_id, status, stats, duration, error=None):

    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
        UPDATE sync_history
        SET completed_at = NOW(),
            duration_seconds = %s,
            status = %s,
            total_line_items = %s,
            placement_breakdown = %s,
            redis_keys_created = %s,
            target_indexes_created = %s,
            error_message = %s
        WHERE id = %s;
    """, (
        duration,
        status,
        stats.get("total_line_items", 0),
        json.dumps(dict(stats.get("placement_counts", {}))),
        stats.get("redis_keys_created", 0),
        stats.get("target_indexes_created", 0),
        error,
        sync_id
    ))

    conn.commit()
    cur.close()
    conn.close()

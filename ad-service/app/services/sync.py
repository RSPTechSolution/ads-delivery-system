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


# ========================================================
# MAIN SYNC
# ========================================================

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
        log_debug(sync_id, "INFO", "FETCH_START", "Fetching Drupal export")

        response = requests.get(
            DRUPAL_EXPORT_URL,
            auth=HTTPBasicAuth(NGINX_USER, NGINX_PASS),
            timeout=60
        )
        response.raise_for_status()

        data = response.json()
        store_raw_snapshot(sync_id, data)

        line_items = data.get("line_items", [])
        stats["total_line_items"] = len(line_items)

        log_debug(sync_id, "INFO", "FETCH_SUCCESS",
                  f"Fetched {len(line_items)} line items")

        # Store temp data in Postgres
        store_line_items_tmp(sync_id, line_items)

        # Build Redis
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

        log_debug(sync_id, "INFO", "SYNC_COMPLETE",
                  f"Sync completed in {duration}s")

        return {
            "status": "success",
            "duration_sec": duration
        }

    except Exception as e:

        duration = round(time.time() - start_time, 2)
        error_trace = traceback.format_exc()

        logger.error("Sync failed")
        logger.error(error_trace)

        log_debug(sync_id, "ERROR", "SYNC_FAILED",
                  str(e), {"trace": error_trace})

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


# ========================================================
# DEBUG LOGGING
# ========================================================

def log_debug(sync_id, level, step, message, payload=None):
    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO sync_debug_log (sync_id, level, step, message, payload)
        VALUES (%s, %s, %s, %s, %s)
    """, (
        sync_id,
        level,
        step,
        message,
        json.dumps(payload) if payload else None
    ))

    conn.commit()
    cur.close()
    conn.close()


# ========================================================
# RAW SNAPSHOT STORAGE
# ========================================================

def store_raw_snapshot(sync_id, data):
    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO sync_raw_payload (sync_id, raw_json)
        VALUES (%s, %s)
    """, (
        sync_id,
        json.dumps(data)
    ))

    conn.commit()
    cur.close()
    conn.close()


# ========================================================
# TEMP POSTGRES STORAGE
# ========================================================

def store_line_items_tmp(sync_id, line_items):

    conn = get_db()
    cur = conn.cursor()

    cur.execute("DELETE FROM sync_line_items_tmp WHERE sync_id = %s", (sync_id,))
    cur.execute("DELETE FROM sync_line_item_targets_tmp WHERE sync_id = %s", (sync_id,))

    for item in line_items:

        cur.execute("""
            INSERT INTO sync_line_items_tmp (
                sync_id,
                line_item_id,
                title,
                placement_type,
                company_id,
                creative_id,
                media_url,
                redirect_url,
                video_wrapper,
                active,
                start_ts,
                end_ts
            ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """, (
            sync_id,
            item["id"],
            item["title"],
            item["placement_type"]["label"],
            item["company_id"],
            item["creative_id"],
            item["media_url"],
            item["redirect_url"],
            item["video_wrapper"],
            item["active"],
            item["start_ts"],
            item["end_ts"],
        ))

        # Targeting
        insert_targets(cur, sync_id, item)

    conn.commit()
    cur.close()
    conn.close()


def insert_targets(cur, sync_id, item):

    def insert(index_type, values):
        if not values:
            return
        for val in values:
            cur.execute("""
                INSERT INTO sync_line_item_targets_tmp
                (sync_id, line_item_id, index_type, value)
                VALUES (%s, %s, %s, %s)
            """, (sync_id, item["id"], index_type, val))

    insert("topic", item.get("topics"))
    insert("product_type", item.get("product_types"))
    insert("product_group", item.get("product_groups"))
    insert("about", item.get("about"))
    insert("tag", item.get("tags"))
    insert("leaderboard", item.get("leaderboard_targeting"))
    insert("geo_include", item.get("geo_include"))
    insert("geo_exclude", item.get("geo_exclude"))


# ========================================================
# REDIS BUILD
# ========================================================

def clear_tmp_namespace():
    for key in redis_client.scan_iter(f"{TMP_PREFIX}*"):
        redis_client.delete(key)


def build_redis_structure(line_items, stats):

    for item in line_items:

        line_id = item["id"]
        placement = item["placement_type"]["label"]

        stats["placement_counts"][placement] += 1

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

        add_to_index("topic", item.get("topics"), line_id, stats)
        add_to_index("product_type", item.get("product_types"), line_id, stats)
        add_to_index("product_group", item.get("product_groups"), line_id, stats)
        add_to_index("about", item.get("about"), line_id, stats)
        add_to_index("tag", item.get("tags"), line_id, stats)
        add_to_index("leaderboard", item.get("leaderboard_targeting"), line_id, stats)
        add_to_index("geo_include", item.get("geo_include"), line_id, stats)
        add_to_index("geo_exclude", item.get("geo_exclude"), line_id, stats)

        redis_client.set(
            f"{TMP_PREFIX}delivery:{placement}:{line_id}",
            0
        )
        stats["redis_keys_created"] += 1


def add_to_index(index_name, values, line_id, stats):
    if not values:
        return
    for val in values:
        redis_client.sadd(
            f"{TMP_PREFIX}idx:{index_name}:{val}",
            line_id
        )
        stats["target_indexes_created"] += 1


# ========================================================
# SAFE PROMOTION
# ========================================================

def promote_tmp_to_live(stats):

    # Delete ONLY structural keys, NOT stats or memory
    for key in redis_client.scan_iter("pp:idx:*"):
        redis_client.delete(key)

    for key in redis_client.scan_iter("pp:lineitem:*"):
        redis_client.delete(key)

    for key in redis_client.scan_iter("pp:delivery:*"):
        redis_client.delete(key)

    # Rename tmp → live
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

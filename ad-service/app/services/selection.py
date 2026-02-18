import time
from ..core.database import redis_client


# =========================================================
# MAIN AD SELECTION (DETERMINISTIC ROTATION)
# =========================================================

def select_ad(placement_type: str, page_context: dict | None = None):

    redis_key = f"pp:idx:placement:{placement_type}"
    line_ids = redis_client.lrange(redis_key, 0, -1)

    if not line_ids:
        return None

    now = int(time.time())
    eligible = []

    for line_id in line_ids:

        meta_key = f"pp:lineitem:{line_id}:meta"
        meta = redis_client.hgetall(meta_key)
        if not meta:
            continue

        # Ensure string decoding safety
        active = meta.get("active")
        if active is None or str(active) != "1":
            continue

        # --------------------
        # DATE WINDOW CHECK
        # --------------------
        start_ts = meta.get("start_ts")
        end_ts = meta.get("end_ts")

        if start_ts and start_ts != "":
            if int(start_ts) > now:
                continue

        if end_ts and end_ts != "":
            if int(end_ts) < now:
                continue

        # --------------------
        # TARGETING CHECK
        # --------------------
        if page_context:
            if not targeting_match(line_id, page_context):
                continue

        eligible.append(line_id)

    if not eligible:
        return None

    # --------------------
    # LOWEST DELIVERY WINS
    # --------------------
    pipe = redis_client.pipeline()

    for x in eligible:
        pipe.get(f"pp:delivery:{placement_type}:{x}")

    delivery_counts = pipe.execute()

    selected = min(
        zip(eligible, delivery_counts),
        key=lambda pair: int(pair[1] or 0)
    )[0]

    return build_ad_response(selected, placement_type)


# =========================================================
# TARGETING MATCH
# =========================================================

def targeting_match(line_id: str, page_context: dict) -> bool:

    # Example page_context:
    # {
    #   "topic": 12,
    #   "product_type": 5,
    #   "geo": "US"
    # }

    # Topic
    topic = page_context.get("topic")
    if topic:
        if not redis_client.sismember(f"pp:idx:topic:{topic}", line_id):
            return False

    # Product Type
    product_type = page_context.get("product_type")
    if product_type:
        if not redis_client.sismember(f"pp:idx:product_type:{product_type}", line_id):
            return False

    # Product Group
    product_group = page_context.get("product_group")
    if product_group:
        if not redis_client.sismember(f"pp:idx:product_group:{product_group}", line_id):
            return False

    # Geo Include
    geo = page_context.get("geo")
    if geo:
        include_key = f"pp:idx:geo_include:{geo}"
        if redis_client.exists(include_key):
            if not redis_client.sismember(include_key, line_id):
                return False

        # Geo Exclude
        exclude_key = f"pp:idx:geo_exclude:{geo}"
        if redis_client.sismember(exclude_key, line_id):
            return False

    return True


# =========================================================
# BUILD FINAL RESPONSE
# =========================================================

def build_ad_response(line_id: str, placement_type: str):

    meta = redis_client.hgetall(f"pp:lineitem:{line_id}:meta")

    if not meta:
        return None

    return {
        "line_item_id": int(line_id),
        "creative_id": meta.get("creative_id") or "",
        "media_url": meta.get("media_url") or "",
        "redirect_url": meta.get("redirect_url") or "",
        "placement_type": placement_type
    }


# =========================================================
# DELIVERY INCREMENT (CALL ASYNC)
# =========================================================

def increment_delivery(placement_type: str, line_id: int):
    redis_client.incr(f"pp:delivery:{placement_type}:{line_id}")

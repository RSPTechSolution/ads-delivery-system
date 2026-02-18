from fastapi import APIRouter, Request, Body, HTTPException
from fastapi.responses import HTMLResponse
from ..core.database import get_db, redis_client
from ..core.templates import templates

router = APIRouter(prefix="/admin")


# =========================================================
# SORT PAGE (HTML)
# =========================================================

@router.get("/sort", response_class=HTMLResponse)
def sort_page(request: Request, placement_type: str = "leaderboard"):

    conn = get_db()
    cur = conn.cursor()

    # Get latest successful sync
    cur.execute("""
        SELECT id FROM sync_history
        WHERE status = 'success'
        ORDER BY id DESC LIMIT 1
    """)
    row = cur.fetchone()

    if not row:
        cur.close()
        conn.close()
        raise HTTPException(status_code=400, detail="No successful sync found")

    latest_sync = row[0]

    cur.execute("""
        SELECT 
            s.line_item_id,
            s.title,
            COALESCE(o.sort_order, 9999) as sort_order
        FROM sync_line_items_tmp s
        LEFT JOIN campaign_sort_order o
          ON s.line_item_id = o.line_item_id
          AND s.placement_type = o.placement_type
        WHERE s.sync_id = %s
          AND s.placement_type = %s
        ORDER BY sort_order ASC, s.line_item_id ASC
    """, (latest_sync, placement_type))

    campaigns = cur.fetchall()

    cur.close()
    conn.close()

    return templates.TemplateResponse("sort.html", {
        "request": request,
        "placement_type": placement_type,
        "campaigns": campaigns
    })


# =========================================================
# SAVE SORT ORDER
# =========================================================

@router.post("/save-sort")
def save_sort(data: dict = Body(...)):

    placement_type = data["placement_type"]
    ordered_ids = data["ordered_ids"]

    if not ordered_ids:
        raise HTTPException(status_code=400, detail="No campaigns provided")

    conn = get_db()
    cur = conn.cursor()

    # Save manual order
    for index, line_id in enumerate(ordered_ids):
        cur.execute("""
            INSERT INTO campaign_sort_order
            (placement_type, line_item_id, sort_order)
            VALUES (%s, %s, %s)
            ON CONFLICT (placement_type, line_item_id)
            DO UPDATE SET sort_order = EXCLUDED.sort_order,
                          updated_at = NOW()
        """, (placement_type, line_id, index))

    conn.commit()
    cur.close()
    conn.close()

    # Update Redis atomically
    update_redis_placement(placement_type)

    return {"status": "ok"}


# =========================================================
# ATOMIC REDIS UPDATE
# =========================================================

def update_redis_placement(placement_type: str):

    conn = get_db()
    cur = conn.cursor()

    # Get latest successful sync
    cur.execute("""
        SELECT id FROM sync_history
        WHERE status = 'success'
        ORDER BY id DESC LIMIT 1
    """)
    row = cur.fetchone()

    if not row:
        cur.close()
        conn.close()
        return

    latest_sync = row[0]

    # Merge manual sort with sync campaigns
    cur.execute("""
        SELECT s.line_item_id,
               COALESCE(o.sort_order, 9999) as sort_order
        FROM sync_line_items_tmp s
        LEFT JOIN campaign_sort_order o
          ON s.line_item_id = o.line_item_id
          AND s.placement_type = o.placement_type
        WHERE s.sync_id = %s
          AND s.placement_type = %s
        ORDER BY sort_order ASC, s.line_item_id ASC
    """, (latest_sync, placement_type))

    rows = cur.fetchall()

    cur.close()
    conn.close()

    live_key = f"pp:idx:placement:{placement_type}"
    tmp_key = f"pp_tmp:placement_update:{placement_type}"

    # Build temporary list
    redis_client.delete(tmp_key)

    for row in rows:
        redis_client.rpush(tmp_key, row[0])

    # Atomic swap (safe replacement)
    if redis_client.exists(tmp_key):
        redis_client.rename(tmp_key, live_key)

from fastapi import APIRouter, Depends
from ..core.database import get_db
from ..dependencies.auth import require_user

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/share")
def share_report(placement_type: str):
    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
        SELECT
          c.id AS campaign_id,
          c.name,
          c.target_share,
          COUNT(i.id) AS impressions,
          ROUND(
            COUNT(i.id) * 100.0 /
            NULLIF(SUM(COUNT(i.id)) OVER (), 0),
            2
          ) AS delivered_share
        FROM campaigns c
        LEFT JOIN ad_impressions i
          ON i.campaign_id = c.id
         AND i.placement_type = %s
        WHERE c.status = 'active'
        GROUP BY c.id, c.name, c.target_share
        ORDER BY delivered_share DESC;
    """, (placement_type,))

    rows = cur.fetchall()
    cur.close()
    conn.close()

    return [
        {
            "campaign_id": r[0],
            "campaign_name": r[1],
            "promised_share": r[2],
            "impressions": r[3],
            "delivered_share": r[4]
        }
        for r in rows
    ]

@router.get("/delivery_delta")
def delivery_delta(placement_type: str):
    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
        SELECT
          c.id,
          c.name,
          c.target_share,
          ROUND(
            COUNT(i.id) * 100.0 /
            NULLIF(SUM(COUNT(i.id)) OVER (), 0),
            2
          ) AS actual_share,
          ROUND(
            (
              COUNT(i.id) * 100.0 /
              NULLIF(SUM(COUNT(i.id)) OVER (), 0)
            ) - c.target_share,
            2
          ) AS delta
        FROM campaigns c
        LEFT JOIN ad_impressions i
          ON i.campaign_id = c.id
         AND i.placement_type = %s
        GROUP BY c.id, c.name, c.target_share
        ORDER BY delta;
    """, (placement_type,))

    rows = cur.fetchall()
    cur.close()
    conn.close()

    return [
        {
            "campaign_id": r[0],
            "campaign_name": r[1],
            "promised_share": r[2],
            "actual_share": r[3],
            "delta": r[4]
        }
        for r in rows
    ]


@router.get("/context")
def context_report(campaign_id: int):
    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
        SELECT
          context_id,
          COUNT(*) AS impressions
        FROM ad_impressions
        WHERE campaign_id = %s
        GROUP BY context_id
        ORDER BY impressions DESC;
    """, (campaign_id,))

    rows = cur.fetchall()
    cur.close()
    conn.close()

    return [
        {
            "context_id": r[0],
            "impressions": r[1]
        }
        for r in rows
    ]


@router.get("/quality")
def quality_report():
    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
        SELECT
          campaign_id,
          COUNT(*) FILTER (WHERE repeat_override = true) AS forced_repeats,
          COUNT(*) AS total,
          ROUND(
            COUNT(*) FILTER (WHERE repeat_override = true) * 100.0 /
            NULLIF(COUNT(*), 0),
            2
          ) AS repeat_rate
        FROM ad_impressions
        GROUP BY campaign_id
        ORDER BY repeat_rate DESC;
    """)

    rows = cur.fetchall()
    cur.close()
    conn.close()

    return [
        {
            "campaign_id": r[0],
            "forced_repeats": r[1],
            "total_impressions": r[2],
            "repeat_rate": r[3]
        }
        for r in rows
    ]


@router.get("/ctr")
def ctr_report():
    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
        SELECT
          i.campaign_id,
          COUNT(DISTINCT c.id) AS clicks,
          COUNT(DISTINCT i.id) AS impressions,
          ROUND(
            COUNT(DISTINCT c.id) * 100.0 /
            NULLIF(COUNT(DISTINCT i.id), 0),
            2
          ) AS ctr
        FROM ad_impressions i
        LEFT JOIN ad_clicks c
          ON c.campaign_id = i.campaign_id
        GROUP BY i.campaign_id
        ORDER BY ctr DESC;
    """)

    rows = cur.fetchall()
    cur.close()
    conn.close()

    return [
        {
            "campaign_id": r[0],
            "clicks": r[1],
            "impressions": r[2],
            "ctr": r[3]
        }
        for r in rows
    ]

@router.get("/share")
def share_report(
    placement_type: str,
    user=Depends(require_user)
):
    conn = get_db()
    cur = conn.cursor()

    base_query = """
        SELECT
          c.id,
          c.name,
          c.target_share,
          COUNT(i.id) AS impressions
        FROM campaigns c
        LEFT JOIN ad_impressions i
          ON i.campaign_id = c.id
         AND i.placement_type = %s
        WHERE c.status = 'active'
    """

    params = [placement_type]

    if user["role"] == "advertiser":
        base_query += " AND c.advertiser_id = %s"
        params.append(user["advertiser_id"])

    base_query += " GROUP BY c.id, c.name, c.target_share"

    cur.execute(base_query, params)
    rows = cur.fetchall()
    results = []
    total_impressions = sum(row[3] for row in rows)
    
    for r in rows:
        delivered = round(r[3] * 100.0 / total_impressions if total_impressions > 0 else 0, 2)
        target = r[2]
        delta = round(delivered - target, 2)
        results.append({
            "campaign_id": r[0],
            "campaign_name": r[1],
            "promised_share": target,
            "impressions": r[3],
            "delivered_share": delivered,
            "delta": delta
        })

    return results

from fastapi import APIRouter, BackgroundTasks
from fastapi.responses import RedirectResponse
import json

from ..models.schemas import AdRequest, PageAdRequest
from ..core.database import redis_client
from ..services import selection, frequency, tracking

router = APIRouter(prefix="/ad")


# =========================================================
# SINGLE AD REQUEST
# =========================================================

@router.post("/request")
def ad_request(req: AdRequest, background_tasks: BackgroundTasks):

    context_id = tracking.build_context_id(
        req.placement_type,
        req.platform,
        req.focus_area,
        req.capability
    )

    page_context = {
        "topic": req.topic,
        "product_type": req.product_type,
        "product_group": req.product_group,
        "geo": req.geo
    }

    chosen = selection.select_ad(req.placement_type, page_context)

    if not chosen:
        tracking.track_rejection("No Eligible Line Items")
        tracking.track_request_outcome(req.placement_type, is_empty=True)
        return {"ad": None}

    candidate = {
        "campaign_id": chosen["line_item_id"],
        "creative_id": chosen["creative_id"],
        "media_url": chosen["media_url"],
        "redirect_url": chosen["redirect_url"],
        "repeat_override": False
    }

    filtered = frequency.apply_cooldowns(
        [candidate],
        req.visitor_id,
        req.placement_type,
        set(),
        set()
    )

    if not filtered:
        candidate["repeat_override"] = True
        filtered = [candidate]

    chosen_final = filtered[0]

    # --------------------
    # ASYNC TASKS
    # --------------------

    background_tasks.add_task(
        selection.increment_delivery,
        req.placement_type,
        chosen_final["campaign_id"]
    )

    # background_tasks.add_task(
    #     tracking.log_impression,
    #     req.visitor_id,
    #     chosen_final["campaign_id"],
    #     chosen_final["creative_id"],
    #     req.placement_type,
    #     context_id,
    #     req.platform,
    #     chosen_final["repeat_override"],
    #     req.slot_position,       # REQUIRED
    #     req.device_size          # REQUIRED
    # )

    background_tasks.add_task(
        frequency.write_ad_memory,
        req.visitor_id,
        req.placement_type,
        chosen_final["campaign_id"],
        chosen_final["creative_id"]
    )

    tracking.track_request_outcome(req.placement_type, is_empty=False)

    token = tracking.create_click_token(
        campaign_id=chosen_final["campaign_id"],
        creative_id=chosen_final["creative_id"],
        context_id=context_id,
        visitor_id=req.visitor_id,
        redirect_url=chosen_final["redirect_url"]
    )

    return {
        "campaign_id": chosen_final["campaign_id"],
        "creative_id": chosen_final["creative_id"],
        "media_url": chosen_final["media_url"],
        "redirect_url": chosen_final["redirect_url"],
        "click_url": f"/ad/click?t={token}",
        "context_id": context_id,
        "repeat_override": chosen_final["repeat_override"]
    }



# =========================================================
# PAGE REQUEST (MULTI-SLOT SAFE)
# =========================================================

@router.post("/page_request")
def page_ad_request(req: PageAdRequest, background_tasks: BackgroundTasks):

    ads = []
    request_seen_campaigns = set()
    request_seen_creatives = set()

    for slot in req.slots:

        chosen = selection.select_ad(
            slot.placement_type,
            req.page_context
        )

        if not chosen:
            tracking.track_rejection("No Eligible Line Items (Page Slot)")
            tracking.track_request_outcome(slot.placement_type, is_empty=True)
            continue

        # Page safety check
        if chosen["line_item_id"] in request_seen_campaigns:
            # Skip duplicate campaign on same page
            continue

        candidate = {
            "campaign_id": chosen["line_item_id"],
            "creative_id": chosen["creative_id"],
            "media_url": chosen["media_url"],
            "redirect_url": chosen["redirect_url"],
            "repeat_override": False
        }

        filtered = frequency.apply_cooldowns(
            [candidate],
            req.visitor_id,
            slot.placement_type,
            request_seen_creatives,
            request_seen_campaigns
        )

        if not filtered:
            candidate["repeat_override"] = True
            filtered = [candidate]

        chosen_final = filtered[0]

        request_seen_campaigns.add(chosen_final["campaign_id"])
        request_seen_creatives.add(chosen_final["creative_id"])

        background_tasks.add_task(
            selection.increment_delivery,
            slot.placement_type,
            chosen_final["campaign_id"]
        )

        # background_tasks.add_task(
        #     tracking.log_impression,
        #     req.visitor_id,
        #     chosen_final["campaign_id"],
        #     chosen_final["creative_id"],
        #     slot.placement_type,
        #     f"{slot.placement_type}|{req.page_context}",
        #     req.platform,
        #     chosen_final["repeat_override"],
        #     slot.slot_position,
        #     req.device_size
        # )

        background_tasks.add_task(
            frequency.write_ad_memory,
            req.visitor_id,
            slot.placement_type,
            chosen_final["campaign_id"],
            chosen_final["creative_id"]
        )

        tracking.track_request_outcome(slot.placement_type, is_empty=False)

        ads.append({
            "slot_id": slot.slot_id,
            "campaign_id": chosen_final["campaign_id"],
            "creative_id": chosen_final["creative_id"],
            "media_url": chosen_final["media_url"],
            "repeat_override": chosen_final["repeat_override"]
        })

    return {"ads": ads}


# =========================================================
# CLICK TRACKING
# =========================================================

@router.get("/click")
def ad_click(t: str):

    key = f"adclick:{t}"
    raw = redis_client.get(key)

    if not raw:
        return {"error": "Invalid or expired click"}

    data = json.loads(raw)

    tracking.log_click(
        visitor_id=data["visitor_id"],
        campaign_id=data["campaign_id"],
        creative_id=data["creative_id"],
        context_id=data["context_id"],
        slot_position="unknown",
        device_size="desktop"
    )

    return RedirectResponse(
        url=data["redirect_url"],
        status_code=302
    )

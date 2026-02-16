from fastapi import APIRouter, BackgroundTasks
from fastapi.responses import RedirectResponse
import json
from ..models.schemas import AdRequest, PageAdRequest
from ..core.database import redis_client
from ..services import selection, frequency, tracking

router = APIRouter(prefix="/ad")

@router.post("/request")
def ad_request(req: AdRequest, background_tasks: BackgroundTasks):
    context_id = tracking.build_context_id(
        req.placement_type,
        req.platform,
        req.focus_area,
        req.capability
    )

    # Note: Passed req.placement_type instead of req object, as refactored function expects str
    campaigns = selection.fetch_eligible_campaigns(req.placement_type)
    if not campaigns:
        tracking.track_rejection("No Eligible Campaigns")
        tracking.track_request_outcome(req.placement_type, is_empty=True)
        return {"ad": None}

    # Step 3: Fairness
    chosen_campaign_id = selection.pick_campaign_by_share(
        campaigns,
        req.placement_type,
        req.focus_area,
        req.capability
    )


    candidates = selection.build_candidates(chosen_campaign_id)
    if not candidates:
        tracking.track_rejection("No Candidates for Campaign")
        tracking.track_request_outcome(req.placement_type, is_empty=True)
        return {"ad": None}

    # Step 4: Cooldowns
    filtered = frequency.apply_cooldowns(
        candidates,
        req.visitor_id,
        req.placement_type,
        set(),   # empty set for single slot
        set()   # empty set for single slot
    )

    # Never empty slot
    if not filtered:
        # If we had forced repeats, we'd log that here?
        # Actually logic below forces repeats if empty.
        for c in candidates:
            c["repeat_override"] = True
        filtered = candidates

    chosen = filtered[0]

    background_tasks.add_task(
        tracking.log_impression,
        req.visitor_id,
        chosen["campaign_id"],
        chosen["creative_id"],
        req.placement_type,
        context_id,
        req.platform,
        chosen["repeat_override"]
    )

    background_tasks.add_task(
        frequency.write_ad_memory,
        req.visitor_id,
        req.placement_type,
        chosen["campaign_id"],
        chosen["creative_id"]
    )

    # Success Telemetry
    tracking.track_request_outcome(req.placement_type, is_empty=False)

    token = tracking.create_click_token(
        campaign_id=chosen["campaign_id"],
        creative_id=chosen["creative_id"],
        context_id=context_id,
        visitor_id=req.visitor_id,
        redirect_url=chosen["redirect_url"]  # placeholder for now
    )

    return {
        "campaign_id": chosen["campaign_id"],
        "creative_id": chosen["creative_id"],
        "media_url": chosen["media_url"],
        "redirect_url": chosen["redirect_url"],
        "click_url": f"/ad/click?t={token}",
        "context_id": context_id,
        "repeat_override": chosen["repeat_override"]
    }

@router.post("/page_request")
def page_ad_request(
    req: PageAdRequest,
    background_tasks: BackgroundTasks
):
    ads = []
    request_seen_creatives = set()
    request_seen_campaigns = set()

    for slot in req.slots:
        campaigns = selection.fetch_eligible_campaigns(
            slot.placement_type
        )

        if not campaigns:
            tracking.track_rejection("No Eligible Campaigns (Page Slot)")
            tracking.track_request_outcome(slot.placement_type, is_empty=True)
            continue
    
        # Remove campaigns already shown on this page (HARD rule)
        page_safe_campaigns = [
            c for c in campaigns
            if c[0] not in request_seen_campaigns
        ]

        # If all campaigns exhausted, allow reuse as last resort
        if not page_safe_campaigns:
            # We could log a "soft" rejection here or just a note
            page_safe_campaigns = campaigns

        chosen_campaign_id = selection.pick_campaign_by_share(
            page_safe_campaigns,
            slot.placement_type,
            req.page_context.get("focus_area"),
            req.page_context.get("capability")
        )

        candidates = selection.build_candidates(chosen_campaign_id)
        if not candidates:
             tracking.track_rejection("No Candidates for Campaign (Page Slot)")
             tracking.track_request_outcome(slot.placement_type, is_empty=True)
             continue

        filtered = frequency.apply_cooldowns(
            candidates,
            req.visitor_id,
            slot.placement_type,
            request_seen_creatives,
            request_seen_campaigns
        )

        if not filtered:
            # Relax Redis cooldowns ONLY
            page_safe = [
                c for c in candidates
                if c["creative_id"] not in request_seen_creatives
                and c["campaign_id"] not in request_seen_campaigns
            ]

            if page_safe:
                for c in page_safe:
                    c["repeat_override"] = True
                filtered = page_safe
            else:
                # Absolute last resort (single-campaign inventory)
                for c in candidates:
                    c["repeat_override"] = True
                filtered = candidates


        chosen = filtered[0]
        request_seen_creatives.add(chosen["creative_id"])
        request_seen_campaigns.add(chosen["campaign_id"])

        # async logging
        background_tasks.add_task(
            tracking.log_impression,
            req.visitor_id,
            chosen["campaign_id"],
            chosen["creative_id"],
            slot.placement_type,
            f"{slot.placement_type}|{req.page_context}",
            req.platform,
            chosen["repeat_override"]
        )

        background_tasks.add_task(
            frequency.write_ad_memory,
            req.visitor_id,
            slot.placement_type,
            chosen["campaign_id"],
            chosen["creative_id"]
        )

        # Success Telemetry
        tracking.track_request_outcome(slot.placement_type, is_empty=False)

        ads.append({
            "slot_id": slot.slot_id,
            "campaign_id": chosen["campaign_id"],
            "creative_id": chosen["creative_id"],
            "media_url": chosen["media_url"],
            "repeat_override": chosen["repeat_override"]
        })

    return {"ads": ads}


@router.get("/click")
def ad_click(t: str):
    key = f"adclick:{t}"
    raw = redis_client.get(key)

    if not raw:
        return {"error": "Invalid or expired click"}

    data = json.loads(raw)

    # Log click
    tracking.log_click(
        visitor_id=data["visitor_id"],
        campaign_id=data["campaign_id"],
        creative_id=data["creative_id"],
        context_id=data["context_id"]
    )

    # Redirect immediately
    return RedirectResponse(
        url=data["redirect_url"],
        status_code=302
    )

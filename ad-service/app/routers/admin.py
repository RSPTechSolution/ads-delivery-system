from fastapi import APIRouter, BackgroundTasks, HTTPException
from ..services.sync_worker import sync_all_active_campaigns, sync_campaign_to_redis, remove_campaign_from_redis

router = APIRouter(prefix="/admin", tags=["admin"])

@router.post("/sync/full")
def sync_full(background_tasks: BackgroundTasks):
    background_tasks.add_task(sync_all_active_campaigns)
    return {"status": "Full sync started in background"}

@router.post("/sync/{campaign_id}")
def sync_campaign(campaign_id: int, background_tasks: BackgroundTasks):
    background_tasks.add_task(sync_campaign_to_redis, campaign_id)
    return {"status": f"Sync for campaign {campaign_id} started"}

@router.delete("/sync/{campaign_id}")
def remove_campaign(campaign_id: int, background_tasks: BackgroundTasks):
    background_tasks.add_task(remove_campaign_from_redis, campaign_id)
    return {"status": f"Removal for campaign {campaign_id} started"}

from fastapi import APIRouter
from ..services.sync import run_full_sync

router = APIRouter(prefix="/admin")

@router.post("/sync")
def trigger_sync():
    result = run_full_sync()
    return result

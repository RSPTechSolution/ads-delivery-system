from pydantic import BaseModel
from typing import Optional, List, Dict


# =========================================================
# SINGLE AD REQUEST
# =========================================================

class AdRequest(BaseModel):
    visitor_id: str
    placement_type: str
    platform: str

    # Contextual targeting
    focus_area: Optional[str] = None
    capability: Optional[str] = None
    topic: Optional[int] = None
    product_type: Optional[int] = None
    product_group: Optional[int] = None
    geo: Optional[str] = None

    # Required for logging
    slot_position: str
    device_size: str


# =========================================================
# PAGE REQUEST
# =========================================================

class SlotRequest(BaseModel):
    slot_id: str
    placement_type: str
    slot_position: str


class PageAdRequest(BaseModel):
    visitor_id: str
    platform: str
    device_size: str

    page_context: Dict[str, Optional[str | int]]
    slots: List[SlotRequest]

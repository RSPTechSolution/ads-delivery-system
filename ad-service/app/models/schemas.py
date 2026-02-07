from pydantic import BaseModel
from typing import Optional

# --------------------
# Request Model
# --------------------

class AdRequest(BaseModel):
    placement_type: str
    platform: str
    focus_area: str
    capability: Optional[str] = None
    visitor_id: str

class SlotRequest(BaseModel):
    slot_id: str
    placement_type: str

class PageAdRequest(BaseModel):
    platform: str
    visitor_id: str
    page_context: dict
    slots: list[SlotRequest]

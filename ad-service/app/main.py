from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routers import ads
from .routers import reports
from .routers import auth
from .routers import admin
from .services.sync_worker import sync_all_active_campaigns

# --------------------
# App & Clients
# --------------------

app = FastAPI()

@app.on_event("startup")
def initial_sync():
    sync_all_active_campaigns()

origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from starlette.middleware.base import BaseHTTPMiddleware
from fastapi import Request
import time
from .services import tracking

class TimingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        response = await call_next(request)
        process_time = (time.time() - start_time) * 1000
        
        # Only track ad requests for now & ignore OPTIONS
        if request.method != "OPTIONS" and request.url.path in ["/ad/request", "/ad/page_request"]:
            tracking.track_latency(request.url.path, process_time)
            
        return response

app.add_middleware(TimingMiddleware)

app.include_router(ads.router)
app.include_router(reports.router)
app.include_router(auth.router)
app.include_router(admin.router)

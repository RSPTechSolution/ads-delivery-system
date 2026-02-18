from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routers import ads
from .routers import reports
from .routers import auth
from .routers import sorting
from .services.sync import run_full_sync
from .services import admin
from .core.database import redis_client
import asyncio
from fastapi.staticfiles import StaticFiles


# --------------------
# App & Clients
# --------------------

app = FastAPI()
app.mount("/static", StaticFiles(directory="app/static"), name="static")


@app.on_event("startup")
async def initial_sync():
    asyncio.create_task(startup_sync_task())


async def startup_sync_task():
    try:
        # Prevent multiple workers running sync simultaneously
        lock = redis_client.set("pp:sync_lock", "1", nx=True, ex=300)
        if not lock:
            print("Sync already running. Skipping startup sync.")
            return

        print("Running startup sync...")
        run_full_sync()
        print("Startup sync completed.")

        redis_client.delete("pp:sync_lock")

    except Exception as e:
        print(f"Startup sync failed: {e}")
        redis_client.delete("pp:sync_lock")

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
app.include_router(sorting.router)
app.include_router(admin.router)

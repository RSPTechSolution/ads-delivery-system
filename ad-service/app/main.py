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

app.include_router(ads.router)
app.include_router(reports.router)
app.include_router(auth.router)
app.include_router(admin.router)

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routers import ads
from .routers import reports
from .routers import auth

# --------------------
# App & Clients
# --------------------

app = FastAPI()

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

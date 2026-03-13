from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routes.agents import router as agents_router
from app.routes.auth import router as auth_router
from app.routes.dashboard import router as dashboard_router
from app.routes.prediction import router as prediction_router
from app.routes.tickets import router as tickets_router

app = FastAPI(
    title="IT Ticket System Backend",
    version="1.0.0",
    description="FastAPI backend with Supabase data hosting and SLA prediction endpoint.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(tickets_router)
app.include_router(dashboard_router)
app.include_router(agents_router)
app.include_router(prediction_router)


@app.get("/")
def root() -> dict[str, str]:
    return {"status": "ok", "service": "it-ticket-system-backend"}


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "healthy"}

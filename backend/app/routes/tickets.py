from __future__ import annotations

from datetime import datetime, timedelta, timezone
from uuid import uuid4

from fastapi import APIRouter, HTTPException, Query

from app.schemas import TicketCreateRequest, TicketUpdateRequest
from app.supabase_client import get_service_client

router = APIRouter(prefix="/api/tickets", tags=["tickets"])


def _normalize_priority_to_hours(priority: str) -> int:
    mapping = {
        "critical": 4,
        "high": 8,
        "medium": 24,
        "low": 48,
        "1": 4,
        "2": 8,
        "3": 24,
        "4": 48,
    }
    return mapping.get(str(priority).strip().lower(), 24)


def _ticket_to_table_shape(row: dict) -> dict:
    created_at = row.get("created_at")
    created_date = None
    if created_at:
        created_date = str(created_at)[:10]

    return {
        "id": row.get("ticket_id"),
        "title": row.get("title"),
        "category": row.get("category"),
        "priority": row.get("priority"),
        "risk": int(round(float(row.get("predicted_risk") or 0))),
        "status": row.get("status") or "Open",
        "assignee": row.get("assigned_agent") or "Unassigned",
        "created": created_date,
    }


def _ticket_id() -> str:
    return f"TKT-{uuid4().hex[:6].upper()}"


@router.get("")
def get_tickets(
    limit: int = Query(default=50, ge=1, le=200),
    sort: str | None = Query(default="-created"),
    status: str | None = Query(default=None),
    priority: str | None = Query(default=None),
    category: str | None = Query(default=None),
) -> dict:
    supabase = get_service_client()

    query = supabase.table("tickets").select("*")

    if status:
        query = query.eq("status", status)
    if priority:
        query = query.eq("priority", priority)
    if category:
        query = query.eq("category", category)

    if sort == "-created":
        query = query.order("created_at", desc=True)
    elif sort == "created":
        query = query.order("created_at", desc=False)

    response = query.limit(limit).execute()
    rows = response.data or []

    return {
        "tickets": [_ticket_to_table_shape(r) for r in rows],
        "raw": rows,
        "count": len(rows),
    }


@router.get("/{ticket_id}")
def get_ticket(ticket_id: str) -> dict:
    supabase = get_service_client()
    response = supabase.table("tickets").select("*").eq("ticket_id", ticket_id).limit(1).execute()
    rows = response.data or []
    if not rows:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return rows[0]


@router.post("")
def create_ticket(payload: TicketCreateRequest) -> dict:
    supabase = get_service_client()

    now = datetime.now(timezone.utc)
    opened_at = payload.opened_at or now
    due_hours = _normalize_priority_to_hours(payload.priority)
    sla_deadline = opened_at + timedelta(hours=due_hours)

    sla_pred = payload.slaPrediction or {}
    predicted_risk = int(round(float((sla_pred.get("breach_probability") or 0) * 100)))

    record = {
        "ticket_id": _ticket_id(),
        "title": payload.title,
        "description": payload.description,
        "category": payload.category,
        "subcategory": payload.subcategory,
        "priority": payload.priority,
        "impact": payload.impact,
        "urgency": payload.urgency,
        "status": "Open",
        "assigned_agent": payload.assignee,
        "reporter_name": payload.reporter_name,
        "reporter_email": payload.reporter_email,
        "reporter_department": payload.reporter_department,
        "environment": payload.environment,
        "location": payload.location,
        "tags": payload.tags,
        "attachments": payload.attachments,
        "opened_at": opened_at.isoformat(),
        "created_at": now.isoformat(),
        "updated_at": now.isoformat(),
        "sla_deadline": sla_deadline.isoformat(),
        "breach_probability": float(sla_pred.get("breach_probability", 0.0)),
        "breach_flag": bool(sla_pred.get("breach_flag", False)),
        "predicted_risk": predicted_risk,
    }

    response = supabase.table("tickets").insert(record).execute()
    rows = response.data or []
    if not rows:
        raise HTTPException(status_code=500, detail="Failed to create ticket")

    created = rows[0]
    return {
        "ticket": _ticket_to_table_shape(created),
        "raw": created,
    }


@router.put("/{ticket_id}")
def update_ticket(ticket_id: str, payload: TicketUpdateRequest) -> dict:
    supabase = get_service_client()

    updates = payload.model_dump(exclude_none=True)
    if "assignee" in updates:
        updates["assigned_agent"] = updates.pop("assignee")

    updates["updated_at"] = datetime.now(timezone.utc).isoformat()

    response = supabase.table("tickets").update(updates).eq("ticket_id", ticket_id).execute()
    rows = response.data or []
    if not rows:
        raise HTTPException(status_code=404, detail="Ticket not found")

    updated = rows[0]
    return {
        "ticket": _ticket_to_table_shape(updated),
        "raw": updated,
    }


@router.delete("/{ticket_id}")
def delete_ticket(ticket_id: str) -> dict[str, bool]:
    supabase = get_service_client()
    supabase.table("tickets").delete().eq("ticket_id", ticket_id).execute()
    return {"success": True}

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.supabase_client import get_service_client

router = APIRouter(prefix="/api/agents", tags=["agents"])


def _agent_row_to_output(row: dict) -> dict:
    return {
        "id": row.get("agent_code"),
        "name": row.get("name"),
        "department": row.get("department"),
        "specialization": row.get("specialization"),
        "experience": row.get("experience"),
        "availability_status": row.get("availability_status") or "Available",
        "total_assigned": row.get("total_assigned", 0),
        "total_resolved": row.get("total_resolved", 0),
        "open_tickets": row.get("open_tickets", 0),
        "avg_resolution_time": row.get("avg_resolution_time", "0h"),
        "sla_success_rate": row.get("sla_success_rate", 0),
        "csat_avg": row.get("csat_avg", 0),
        "escalation_rate": row.get("escalation_rate", 0),
        "workload_percentage": row.get("workload_percentage", 0),
    }


@router.get("")
def get_agents() -> list[dict]:
    supabase = get_service_client()
    response = supabase.table("agents").select("*").order("name").execute()
    rows = response.data or []
    return [_agent_row_to_output(r) for r in rows]


@router.get("/{agent_id}")
def get_agent(agent_id: str) -> dict:
    supabase = get_service_client()
    response = supabase.table("agents").select("*").eq("agent_code", agent_id).limit(1).execute()
    rows = response.data or []
    if not rows:
        raise HTTPException(status_code=404, detail="Agent not found")
    return _agent_row_to_output(rows[0])


@router.get("/{agent_id}/performance")
def get_agent_performance(agent_id: str) -> dict:
    supabase = get_service_client()

    agent_res = supabase.table("agents").select("*").eq("agent_code", agent_id).limit(1).execute()
    agents = agent_res.data or []
    if not agents:
        raise HTTPException(status_code=404, detail="Agent not found")

    tickets_res = (
        supabase.table("tickets")
        .select("ticket_id,title,priority,status,predicted_risk,sla_deadline")
        .eq("assigned_agent", agents[0].get("name"))
        .order("created_at", desc=True)
        .limit(50)
        .execute()
    )
    tickets = tickets_res.data or []

    return {
        "agent": _agent_row_to_output(agents[0]),
        "tickets": tickets,
    }

from __future__ import annotations

from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from statistics import mean

from fastapi import APIRouter

from app.supabase_client import get_service_client

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


def _parse_dt(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except Exception:
        return None


def _load_tickets() -> list[dict]:
    supabase = get_service_client()
    response = supabase.table("tickets").select("*").limit(5000).execute()
    return response.data or []


@router.get("/stats")
def get_stats() -> dict:
    tickets = _load_tickets()
    now = datetime.now(timezone.utc)

    total = len(tickets)
    high_risk = sum(1 for t in tickets if float(t.get("predicted_risk") or 0) >= 70)

    resolved_or_closed = [t for t in tickets if (t.get("status") or "").lower() in {"resolved", "closed"}]
    breached = 0
    for t in resolved_or_closed:
        resolved_at = _parse_dt(t.get("resolved_at"))
        sla_deadline = _parse_dt(t.get("sla_deadline"))
        if resolved_at and sla_deadline and resolved_at > sla_deadline:
            breached += 1

    breach_rate = round((breached / max(1, len(resolved_or_closed))) * 100, 1)

    csat_vals = [float(t.get("csat_score")) for t in tickets if t.get("csat_score") is not None]
    avg_csat = round(mean(csat_vals), 2) if csat_vals else 0.0

    current_start = now - timedelta(days=30)
    previous_start = now - timedelta(days=60)

    current_total = 0
    previous_total = 0
    for t in tickets:
        created_at = _parse_dt(t.get("created_at"))
        if not created_at:
            continue
        if created_at >= current_start:
            current_total += 1
        elif previous_start <= created_at < current_start:
            previous_total += 1

    if previous_total == 0:
        total_trend = "+0%"
    else:
        pct = ((current_total - previous_total) / previous_total) * 100
        sign = "+" if pct >= 0 else ""
        total_trend = f"{sign}{pct:.1f}%"

    return {
        "totalTickets": total,
        "totalTicketsTrend": total_trend,
        "totalTicketsTrendDir": "up" if current_total >= previous_total else "down",
        "highRisk": high_risk,
        "highRiskTrend": "+0%",
        "highRiskTrendDir": "up",
        "slaBreach": breach_rate,
        "slaBreachTrend": "0%",
        "slaBreachTrendDir": "down",
        "slaBreachSubtitle": "based on resolved tickets",
        "avgCsat": avg_csat,
        "avgCsatTrend": "+0.0",
        "avgCsatTrendDir": "up",
    }


@router.get("/charts/ticket-volume")
def chart_ticket_volume() -> list[dict]:
    tickets = _load_tickets()
    now = datetime.now(timezone.utc)

    months = []
    month_keys = []
    cursor = datetime(now.year, now.month, 1, tzinfo=timezone.utc)
    for _ in range(12):
        months.append(cursor.strftime("%b"))
        month_keys.append((cursor.year, cursor.month))
        if cursor.month == 1:
            cursor = datetime(cursor.year - 1, 12, 1, tzinfo=timezone.utc)
        else:
            cursor = datetime(cursor.year, cursor.month - 1, 1, tzinfo=timezone.utc)

    months.reverse()
    month_keys.reverse()

    opened_counts = Counter()
    resolved_counts = Counter()

    for t in tickets:
        opened = _parse_dt(t.get("opened_at") or t.get("created_at"))
        if opened:
            opened_counts[(opened.year, opened.month)] += 1

        resolved = _parse_dt(t.get("resolved_at"))
        if resolved:
            resolved_counts[(resolved.year, resolved.month)] += 1

    points = []
    pending_running = 0
    for key, name in zip(month_keys, months):
        opened = opened_counts.get(key, 0)
        resolved = resolved_counts.get(key, 0)
        pending_running = max(0, pending_running + opened - resolved)
        points.append(
            {
                "month": name,
                "opened": opened,
                "resolved": resolved,
                "pending": pending_running,
            }
        )
    return points


@router.get("/charts/category-distribution")
def chart_category_distribution() -> list[dict]:
    tickets = _load_tickets()
    counts = Counter((t.get("category") or "Other") for t in tickets)
    return [{"name": k, "value": v} for k, v in counts.most_common()]


@router.get("/charts/priority-distribution")
def chart_priority_distribution() -> list[dict]:
    tickets = _load_tickets()
    order = ["Critical", "High", "Medium", "Low", "Info"]
    counts = Counter((t.get("priority") or "Low") for t in tickets)
    return [{"priority": p, "count": counts.get(p, 0)} for p in order if counts.get(p, 0) > 0 or p in {"Critical", "High", "Medium", "Low"}]


@router.get("/charts/sla-trend")
def chart_sla_trend() -> list[dict]:
    tickets = _load_tickets()
    now = datetime.now(timezone.utc)

    week_starts = []
    current = now - timedelta(days=now.weekday())
    current = datetime(current.year, current.month, current.day, tzinfo=timezone.utc)
    for _ in range(12):
        week_starts.append(current)
        current -= timedelta(weeks=1)
    week_starts.reverse()

    series = []
    for idx, start in enumerate(week_starts, start=1):
        end = start + timedelta(days=7)
        bucket = []
        for t in tickets:
            opened = _parse_dt(t.get("opened_at") or t.get("created_at"))
            if opened and start <= opened < end:
                bucket.append(t)

        if bucket:
            breached = 0
            for t in bucket:
                deadline = _parse_dt(t.get("sla_deadline"))
                resolved = _parse_dt(t.get("resolved_at"))
                status = (t.get("status") or "").lower()
                if deadline is None:
                    continue
                if status in {"resolved", "closed"} and resolved and resolved > deadline:
                    breached += 1
                elif status not in {"resolved", "closed"} and now > deadline:
                    breached += 1

            breach_rate = round((breached / len(bucket)) * 100, 1)
        else:
            breach_rate = 0.0

        series.append(
            {
                "week": f"W{idx}",
                "breachRate": breach_rate,
                "target": 5,
                "resolved": round(100 - breach_rate, 1),
            }
        )

    return series


@router.get("/charts/agent-performance")
def chart_agent_performance() -> list[dict]:
    supabase = get_service_client()

    agents = supabase.table("agents").select("name").order("name").execute().data or []
    tickets = _load_tickets()

    by_agent: dict[str, list[dict]] = defaultdict(list)
    for t in tickets:
        assignee = t.get("assigned_agent")
        if assignee:
            by_agent[assignee].append(t)

    output = []
    for a in agents:
        name = a.get("name")
        agent_tickets = by_agent.get(name, [])

        resolved = [t for t in agent_tickets if (t.get("status") or "").lower() in {"resolved", "closed"}]
        resolved_count = len(resolved)

        durations = []
        for t in resolved:
            opened = _parse_dt(t.get("opened_at") or t.get("created_at"))
            closed = _parse_dt(t.get("resolved_at"))
            if opened and closed and closed > opened:
                durations.append((closed - opened).total_seconds() / 3600)

        csat_vals = [float(t.get("csat_score")) for t in resolved if t.get("csat_score") is not None]

        output.append(
            {
                "agent": name,
                "resolved": resolved_count,
                "avgTime": round(mean(durations), 1) if durations else 0.0,
                "csat": round(mean(csat_vals), 1) if csat_vals else 0.0,
            }
        )

    output.sort(key=lambda x: x["resolved"], reverse=True)
    return output[:10]


@router.get("/charts/resolution-time")
def chart_resolution_time() -> list[dict]:
    tickets = _load_tickets()
    resolved = [t for t in tickets if (t.get("status") or "").lower() in {"resolved", "closed"}]

    buckets = [
        ("<1h", 0, 1),
        ("1-4h", 1, 4),
        ("4-8h", 4, 8),
        ("8-24h", 8, 24),
        ("1-2d", 24, 48),
        ("2-5d", 48, 120),
        ("5d+", 120, float("inf")),
    ]
    counts = {name: 0 for name, _, _ in buckets}

    for t in resolved:
        opened = _parse_dt(t.get("opened_at") or t.get("created_at"))
        closed = _parse_dt(t.get("resolved_at"))
        if not opened or not closed or closed <= opened:
            continue
        hours = (closed - opened).total_seconds() / 3600
        for name, lo, hi in buckets:
            if lo <= hours < hi:
                counts[name] += 1
                break

    total = sum(counts.values())
    running = 0
    series = []
    for name, _, _ in buckets:
        count = counts[name]
        running += count
        cumulative = (running / total) * 100 if total else 0
        series.append({"range": name, "count": count, "cumulative": round(cumulative, 1)})

    return series

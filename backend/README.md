# Backend (FastAPI + Supabase)

This backend serves the frontend API contract and stores operational data in Supabase.

## Features

- Auth endpoints using Supabase Auth
- Ticket CRUD endpoints backed by Supabase Postgres
- Dashboard analytics endpoints
- Agents endpoints
- SLA prediction endpoint (`POST /predict/sla`) using:
  - trained model (`models/sla_breach_model.joblib`) when available
  - heuristic fallback when model inference fails

## Folder Structure

- `app/main.py`: FastAPI app entrypoint
- `app/routes/`: Route modules
- `app/services/prediction.py`: SLA prediction service
- `supabase/schema.sql`: Database schema
- `supabase/seed.sql`: Seed data
- `.env.example`: required environment variables

## 1) Create Supabase Project

1. Create a Supabase project.
2. Open SQL Editor and run:
   - `backend/supabase/schema.sql`
   - `backend/supabase/seed.sql`
3. In Supabase project settings, copy:
   - Project URL
   - anon key
   - service_role key

## 2) Configure Environment

1. Copy `.env.example` to `.env` inside `backend/`.
2. Fill in values for:
   - `SUPABASE_URL`
   - `SUPABASE_ANON_KEY`
   - `SUPABASE_SERVICE_ROLE_KEY`

## 3) Install and Run

From project root:

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Python Version Note

- Python 3.14 can install the backend API dependencies above.
- Full model-based SLA inference (pandas/scikit-learn runtime) may not have prebuilt wheels on 3.14.
- In that case, the backend automatically uses the built-in heuristic SLA predictor.
- For model-based inference, use Python 3.12 or 3.13 and then install optional ML dependencies:

```bash
pip install pandas numpy scikit-learn
```

## 4) Frontend Connection

Your frontend already defaults to `http://localhost:8000` in `frontend/src/services/api.js`.

Optional override in frontend `.env`:

```bash
VITE_API_URL=http://localhost:8000
```

## API Summary

- `POST /api/auth/login`
- `POST /api/auth/logout`
- `GET /api/auth/me`
- `GET /api/tickets`
- `GET /api/tickets/{ticket_id}`
- `POST /api/tickets`
- `PUT /api/tickets/{ticket_id}`
- `DELETE /api/tickets/{ticket_id}`
- `GET /api/dashboard/stats`
- `GET /api/dashboard/charts/ticket-volume`
- `GET /api/dashboard/charts/category-distribution`
- `GET /api/dashboard/charts/priority-distribution`
- `GET /api/dashboard/charts/sla-trend`
- `GET /api/dashboard/charts/agent-performance`
- `GET /api/dashboard/charts/resolution-time`
- `GET /api/agents`
- `GET /api/agents/{agent_id}`
- `GET /api/agents/{agent_id}/performance`
- `POST /predict/sla`

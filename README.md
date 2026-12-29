# LeadFlow Routing System

A small full-stack app that manages sales leads and **automatically routes each one to the best-fit advisor**, with a recorded reason for every decision. Built as a portfolio project. **All data is fake.**

**Stack:** Streamlit (UI) · FastAPI + Pydantic (API) · SQLAlchemy · Supabase PostgreSQL · pytest

```
Streamlit  ──HTTP──▶  FastAPI  ──SQLAlchemy──▶  Supabase Postgres
 (frontend)           (backend: routing service)   (leads, advisors,
                                                    assignments, assignment_history)
```

## Features
- **Leads:** create, filter, edit, track status (New → Contacted → Qualified → Converted / Lost)
- **Advisors:** name, email, licensed states, specializations, max capacity, enable/disable, live workload
- **Automatic routing** on lead creation:
  1. Advisor must be active, licensed in the lead's state, specialised in the product, and under capacity
  2. Best match = lowest workload ratio (open leads ÷ capacity), ties go to the least recently assigned
  3. Capacity is enforced on auto, manual and claimed assignments
  4. No match → lead waits in the **Unassigned queue**, where an advisor can claim it. It is also re-routed automatically when a new advisor is added
- **Explainability:** every assignment stores a plain-English reason
- **Assignments:** view lead ↔ advisor, manual reassignment, full change history
- **Dashboard:** total / assigned / unassigned leads, active advisors, workload and status charts

## Run locally
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r backend/requirements.txt -r frontend/requirements.txt
cp .env.example .env            # optional: set DATABASE_URL to Supabase; defaults to local SQLite

cd backend
python ../db/seed.py            # fake demo data
uvicorn app.main:app --reload   # API + docs at http://localhost:8000/docs

# in a second terminal
cd frontend && streamlit run app.py
```

## Supabase setup
1. Create a free project, then copy the connection string (Project Settings → Database)
2. Put it in `.env` as `DATABASE_URL=postgresql+psycopg2://...`
3. Tables are created on API start-up (or run `db/schema.sql` in the SQL editor)

## Tests
```bash
cd backend && pytest
```
Covers the routing rules: state/product matching, inactive advisors, workload balancing, capacity limits, history logging and queue pickup.

## Design notes
- Workload is **calculated** (open leads per advisor), never stored, so it can't drift
- `assignments` holds the current owner; `assignment_history` is an append-only audit log
- Routing is a plain function in `backend/app/services/routing.py`, easy to read and test

## Out of scope (deliberately kept simple)
Authentication/roles, notifications, background jobs. A production version would add auth and per-advisor logins.

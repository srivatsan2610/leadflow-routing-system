# LeadFlow Routing System

A small full-stack app that manages sales leads and **automatically routes each one to the best-fit advisor**, with a recorded reason for every decision. Built as a portfolio project. **All data is fake.**

**Live demo:** [https://leadflow-routing-system-mtbvwqm7zjoho597phqn3a.streamlit.app/](https://leadflow-routing-system-mtbvwqm7zjoho597phqn3a.streamlit.app/) (free tier: may take ~30 seconds to wake up)

![Dashboard](docs/screenshots/dashboard.png)

**Stack:** Streamlit (UI) · FastAPI + Pydantic (API) · SQLAlchemy · Supabase PostgreSQL · pytest

```
Streamlit  ──HTTP──▶  FastAPI  ──SQLAlchemy──▶  Supabase Postgres
 (frontend)           (backend: routing service)   (leads, advisors,
                                                    assignments, assignment_history)
```

## Screenshots
| Advisors: capacity and live workload | Assignments: why each advisor was chosen |
|---|---|
| ![Advisors](docs/screenshots/advisors.png) | ![Assignments](docs/screenshots/assignments.png) |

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

## Run locally (one command)
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
streamlit run frontend/app.py
```
The app starts its own local SQLite database and fills it with fake data. No setup needed.

**Optional: run the API as a separate server** (FastAPI docs at `/docs`)
```bash
cd backend && uvicorn app.main:app --reload          # terminal 1
API_URL=http://localhost:8000 streamlit run frontend/app.py   # terminal 2 (from repo root)
```

## Deploy free (Streamlit Community Cloud)
1. Sign in at share.streamlit.io with GitHub, then **New app**, pick this repo, branch `main`, main file `frontend/app.py`
2. Deploy. It starts with a self-seeding demo database (resets when the app restarts)
3. To keep data, create a free Supabase project and add `DATABASE_URL = "postgresql+psycopg2://..."` under the app's **Settings > Secrets**. Tables are created automatically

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

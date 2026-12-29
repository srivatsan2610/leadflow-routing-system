from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Advisor, Assignment, AssignmentHistory, Lead
from ..schemas import AssignmentOut, ClaimIn, HistoryOut, ReassignIn
from ..services import routing

router = APIRouter(prefix="/assignments", tags=["assignments"])


def _get(db, model, id_, label):
    obj = db.get(model, id_)
    if not obj:
        raise HTTPException(404, f"{label} not found")
    return obj


@router.get("", response_model=list[AssignmentOut])
def list_assignments(db: Session = Depends(get_db)):
    rows = db.scalars(select(Assignment).order_by(Assignment.assigned_at.desc())).all()
    return [AssignmentOut(lead_id=a.lead_id, lead_name=a.lead.name, advisor_id=a.advisor_id,
                          advisor_name=a.advisor.name, method=a.method, reason=a.reason,
                          assigned_at=a.assigned_at) for a in rows]


@router.post("/{lead_id}/reassign", response_model=AssignmentOut)
def reassign(lead_id: int, body: ReassignIn, db: Session = Depends(get_db)):
    lead, advisor = _get(db, Lead, lead_id, "Lead"), _get(db, Advisor, body.advisor_id, "Advisor")
    note = body.reason
    if lead.state not in advisor.states or lead.product_interest not in advisor.specializations:
        note += " (override: advisor does not match lead state/product)"
    return _run(lead, lambda: routing.assign(db, lead, advisor, "manual", note))


@router.post("/{lead_id}/claim", response_model=AssignmentOut)
def claim(lead_id: int, body: ClaimIn, db: Session = Depends(get_db)):
    lead, advisor = _get(db, Lead, lead_id, "Lead"), _get(db, Advisor, body.advisor_id, "Advisor")
    if lead.assignment:
        raise HTTPException(409, "Lead is already assigned")
    return _run(lead, lambda: routing.assign(
        db, lead, advisor, "claimed", f"{advisor.name} claimed the lead from the unassigned queue."))


@router.post("/route-unassigned")
def route_unassigned(db: Session = Depends(get_db)):
    return {"assigned": routing.route_unassigned(db)}


@router.get("/{lead_id}/history", response_model=list[HistoryOut])
def history(lead_id: int, db: Session = Depends(get_db)):
    names = {a.id: a.name for a in db.scalars(select(Advisor))}
    rows = db.scalars(select(AssignmentHistory).where(AssignmentHistory.lead_id == lead_id)
                      .order_by(AssignmentHistory.changed_at.desc(), AssignmentHistory.id.desc())).all()
    return [HistoryOut(id=h.id, lead_id=h.lead_id, from_advisor=names.get(h.from_advisor_id),
                       to_advisor=names[h.to_advisor_id], method=h.method, reason=h.reason,
                       changed_at=h.changed_at) for h in rows]


def _run(lead, fn):
    try:
        a = fn()
    except routing.RoutingError as e:
        raise HTTPException(409, str(e))
    return AssignmentOut(lead_id=lead.id, lead_name=lead.name, advisor_id=a.advisor_id,
                         advisor_name=a.advisor.name, method=a.method, reason=a.reason,
                         assigned_at=a.assigned_at)

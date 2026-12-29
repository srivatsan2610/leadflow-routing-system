from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Lead
from ..schemas import LeadCreate, LeadOut, LeadUpdate
from ..services.routing import auto_assign

router = APIRouter(prefix="/leads", tags=["leads"])


def lead_out(l: Lead) -> LeadOut:
    o = LeadOut.model_validate(l)
    if l.assignment:
        o.advisor_id, o.advisor_name = l.assignment.advisor_id, l.assignment.advisor.name
    return o


@router.get("", response_model=list[LeadOut])
def list_leads(status: str | None = None, state: str | None = None,
               unassigned: bool = False, db: Session = Depends(get_db)):
    q = select(Lead).order_by(Lead.created_at.desc())
    if status:
        q = q.where(Lead.status == status)
    if state:
        q = q.where(Lead.state == state.upper())
    leads = db.scalars(q).all()
    if unassigned:
        leads = [l for l in leads if not l.assignment]
    return [lead_out(l) for l in leads]


@router.post("", response_model=LeadOut, status_code=201)
def create_lead(body: LeadCreate, db: Session = Depends(get_db)):
    lead = Lead(**body.model_dump())
    db.add(lead)
    db.commit()
    auto_assign(db, lead)  # routes immediately; stays unassigned if nobody fits
    db.refresh(lead)
    return lead_out(lead)


@router.get("/{lead_id}", response_model=LeadOut)
def get_lead(lead_id: int, db: Session = Depends(get_db)):
    lead = db.get(Lead, lead_id)
    if not lead:
        raise HTTPException(404, "Lead not found")
    return lead_out(lead)


@router.patch("/{lead_id}", response_model=LeadOut)
def update_lead(lead_id: int, body: LeadUpdate, db: Session = Depends(get_db)):
    lead = db.get(Lead, lead_id)
    if not lead:
        raise HTTPException(404, "Lead not found")
    for k, v in body.model_dump(exclude_unset=True).items():
        setattr(lead, k, v)
    lead.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(lead)
    return lead_out(lead)

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Advisor
from ..schemas import AdvisorCreate, AdvisorOut, AdvisorUpdate
from ..services.routing import route_unassigned, workloads

router = APIRouter(prefix="/advisors", tags=["advisors"])


def _out(a: Advisor, load: dict) -> AdvisorOut:
    o = AdvisorOut.model_validate(a)
    o.workload = load.get(a.id, 0)
    return o


@router.get("", response_model=list[AdvisorOut])
def list_advisors(db: Session = Depends(get_db)):
    load = workloads(db)
    return [_out(a, load) for a in db.scalars(select(Advisor).order_by(Advisor.name))]


@router.post("", response_model=AdvisorOut, status_code=201)
def create_advisor(body: AdvisorCreate, db: Session = Depends(get_db)):
    a = Advisor(**body.model_dump())
    db.add(a)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "An advisor with this email already exists")
    route_unassigned(db)  # new capacity may unlock waiting leads
    return _out(a, workloads(db))


@router.patch("/{advisor_id}", response_model=AdvisorOut)
def update_advisor(advisor_id: int, body: AdvisorUpdate, db: Session = Depends(get_db)):
    a = db.get(Advisor, advisor_id)
    if not a:
        raise HTTPException(404, "Advisor not found")
    for k, v in body.model_dump(exclude_unset=True).items():
        setattr(a, k, v)
    db.commit()
    return _out(a, workloads(db))

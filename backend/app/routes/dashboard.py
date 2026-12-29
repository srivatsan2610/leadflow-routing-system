from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Advisor, Assignment, Lead
from ..services.routing import workloads

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("")
def stats(db: Session = Depends(get_db)):
    total = db.scalar(select(func.count(Lead.id)))
    assigned = db.scalar(select(func.count(Assignment.id)))
    load = workloads(db)
    advisors = db.scalars(select(Advisor).where(Advisor.is_active.is_(True))).all()
    by_status = dict(db.execute(select(Lead.status, func.count()).group_by(Lead.status)).all())
    return {
        "total_leads": total,
        "assigned_leads": assigned,
        "unassigned_leads": total - assigned,
        "active_advisors": len(advisors),
        "leads_by_status": by_status,
        "advisor_workload": [{"advisor": a.name, "open_leads": load.get(a.id, 0),
                              "capacity": a.max_capacity} for a in advisors],
    }

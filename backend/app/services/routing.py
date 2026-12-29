"""Lead routing: pick the best advisor and record why."""
from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..models import Advisor, Assignment, AssignmentHistory, Lead

OPEN_STATUSES = ("New", "Contacted", "Qualified")  # count toward workload


class RoutingError(Exception):
    pass


def workloads(db: Session) -> dict[int, int]:
    """advisor_id -> number of open leads currently assigned."""
    rows = db.execute(
        select(Assignment.advisor_id, func.count())
        .join(Lead, Lead.id == Assignment.lead_id)
        .where(Lead.status.in_(OPEN_STATUSES))
        .group_by(Assignment.advisor_id)
    ).all()
    return {a: c for a, c in rows}


def last_assigned(db: Session) -> dict[int, datetime]:
    rows = db.execute(
        select(Assignment.advisor_id, func.max(Assignment.assigned_at)).group_by(Assignment.advisor_id)
    ).all()
    return {a: t for a, t in rows}


def eligible_advisors(db: Session, lead: Lead) -> list[tuple[Advisor, int]]:
    """Active, licensed in state, specialised in product, under capacity.
    Sorted best first: lowest workload ratio, then least recently assigned."""
    load = workloads(db)
    last = last_assigned(db)
    epoch = datetime.min.replace(tzinfo=timezone.utc)
    out = []
    for a in db.scalars(select(Advisor).where(Advisor.is_active.is_(True))):
        n = load.get(a.id, 0)
        if lead.state in a.states and lead.product_interest in a.specializations and n < a.max_capacity:
            out.append((a, n))

    def key(item):
        a, n = item
        t = last.get(a.id, epoch)
        return (n / a.max_capacity, t.replace(tzinfo=t.tzinfo or timezone.utc))

    return sorted(out, key=key)


def assign(db: Session, lead: Lead, advisor: Advisor, method: str, reason: str) -> Assignment:
    """Create or change the lead's assignment, enforcing capacity, and log history."""
    if not advisor.is_active:
        raise RoutingError(f"{advisor.name} is disabled")
    current = lead.assignment
    if current and current.advisor_id == advisor.id:
        raise RoutingError("Lead is already assigned to this advisor")
    if workloads(db).get(advisor.id, 0) >= advisor.max_capacity:
        raise RoutingError(f"{advisor.name} is at capacity ({advisor.max_capacity})")

    db.add(AssignmentHistory(
        lead_id=lead.id, from_advisor_id=current.advisor_id if current else None,
        to_advisor_id=advisor.id, method=method, reason=reason))
    if current:
        current.advisor_id, current.method, current.reason = advisor.id, method, reason
        current.assigned_at = datetime.now(timezone.utc)
        result = current
    else:
        result = Assignment(lead_id=lead.id, advisor_id=advisor.id, method=method, reason=reason)
        db.add(result)
    db.commit()
    db.refresh(lead)
    return result


def auto_assign(db: Session, lead: Lead) -> Assignment | None:
    """Route a lead to the best eligible advisor; None leaves it in the unassigned queue."""
    if lead.assignment:
        return lead.assignment
    ranked = eligible_advisors(db, lead)
    if not ranked:
        return None
    best, n = ranked[0]
    reason = (
        f"Licensed in {lead.state} and specialises in {lead.product_interest}. "
        f"Lowest workload ratio ({n}/{best.max_capacity}) among {len(ranked)} eligible advisor(s)."
    )
    return assign(db, lead, best, "auto", reason)


def route_unassigned(db: Session) -> int:
    leads = db.scalars(select(Lead).outerjoin(Assignment).where(Assignment.id.is_(None))).all()
    return sum(1 for l in leads if auto_assign(db, l))

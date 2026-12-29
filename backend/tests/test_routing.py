import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base
from app.models import Advisor, Lead
from app.services import routing


@pytest.fixture
def db():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    with sessionmaker(bind=engine)() as s:
        yield s


def advisor(db, name, states=("CT",), specs=("Annuities",), cap=2, active=True):
    a = Advisor(name=name, email=f"{name}@x.com", states=list(states),
                specializations=list(specs), max_capacity=cap, is_active=active)
    db.add(a); db.commit()
    return a


def lead(db, state="CT", product="Annuities", n=1):
    l = Lead(name=f"L{n}", email=f"l{n}@x.com", state=state, product_interest=product)
    db.add(l); db.commit()
    return l


def test_matches_state_and_product(db):
    advisor(db, "wrong_state", states=("NY",))
    advisor(db, "wrong_product", specs=("Disability",))
    ok = advisor(db, "ok")
    assert routing.auto_assign(db, lead(db)).advisor_id == ok.id


def test_inactive_advisor_skipped(db):
    advisor(db, "off", active=False)
    assert routing.auto_assign(db, lead(db)) is None


def test_prefers_lowest_workload(db):
    a, b = advisor(db, "a", cap=4), advisor(db, "b", cap=4)
    first = routing.auto_assign(db, lead(db, n=1))
    second = routing.auto_assign(db, lead(db, n=2))
    assert {first.advisor_id, second.advisor_id} == {a.id, b.id}  # spread, not stacked


def test_capacity_never_exceeded(db):
    advisor(db, "solo", cap=1)
    assert routing.auto_assign(db, lead(db, n=1))
    l2 = lead(db, n=2)
    assert routing.auto_assign(db, l2) is None
    with pytest.raises(routing.RoutingError):
        routing.assign(db, l2, db.query(Advisor).first(), "claimed", "x")


def test_closed_leads_free_capacity(db):
    advisor(db, "solo", cap=1)
    l1 = lead(db, n=1)
    routing.auto_assign(db, l1)
    l1.status = "Converted"; db.commit()
    assert routing.auto_assign(db, lead(db, n=2)) is not None


def test_reassign_logs_history_and_reason(db):
    a, b = advisor(db, "a"), advisor(db, "b")
    l = lead(db)
    first_id = routing.auto_assign(db, l).advisor_id
    target = b if first_id == a.id else a
    routing.assign(db, l, target, "manual", "Rebalancing")
    from app.models import AssignmentHistory
    hist = db.query(AssignmentHistory).order_by(AssignmentHistory.id).all()
    assert [h.method for h in hist] == ["auto", "manual"]
    assert hist[1].from_advisor_id == first_id
    assert "eligible" in hist[0].reason


def test_unassigned_picked_up_when_capacity_appears(db):
    l = lead(db)
    assert routing.auto_assign(db, l) is None
    advisor(db, "new")
    assert routing.route_unassigned(db) == 1

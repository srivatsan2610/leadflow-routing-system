"""Fake demo data. No real people or data."""
import random

from sqlalchemy.orm import Session

from .models import Advisor, Lead
from .schemas import PRODUCTS
from .services.routing import auto_assign

ADVISORS = [
    ("Avery Stone", ["CT", "MA", "NY"], ["Life Insurance", "Annuities"], 6),
    ("Jordan Lee", ["MA", "NH", "VT"], ["Retirement Plans", "Annuities"], 5),
    ("Casey Morgan", ["NY", "NJ", "PA"], ["Disability", "Life Insurance"], 6),
    ("Riley Chen", ["CT", "NY", "NJ"], ["Retirement Plans", "Disability"], 4),
    ("Sam Patel", ["PA", "OH", "NJ"], ["Life Insurance", "Retirement Plans"], 5),
    ("Taylor Brooks", ["MA", "CT"], ["Annuities", "Disability"], 5),
]
FIRST = ["Alex", "Blair", "Drew", "Emery", "Finley", "Harper", "Kai", "Logan", "Morgan", "Parker", "Quinn", "Reese"]
LAST = ["Adams", "Baker", "Clark", "Diaz", "Evans", "Foster", "Gray", "Hayes", "Ivey", "Jones"]
STATES = ["CT", "MA", "NY", "NJ", "PA", "NH", "OH", "VT", "CA"]  # CA: nobody licensed -> unassigned queue


def seed_if_empty(db: Session) -> bool:
    if db.query(Advisor).count():
        return False
    rnd = random.Random(7)
    for name, states, specs, cap in ADVISORS:
        db.add(Advisor(name=name, email=f"{name.split()[0].lower()}@example.com",
                       states=states, specializations=specs, max_capacity=cap))
    db.commit()
    statuses = ["New"] * 4 + ["Contacted"] * 3 + ["Qualified"] * 2 + ["Converted", "Lost"]
    for i in range(40):
        f, l = rnd.choice(FIRST), rnd.choice(LAST)
        lead = Lead(name=f"{f} {l}", email=f"{f}.{l}{i}@example.com".lower(), phone=f"555-01{i:02d}",
                    state=rnd.choice(STATES), product_interest=rnd.choice(PRODUCTS),
                    status=rnd.choice(statuses))
        db.add(lead)
        db.commit()
        auto_assign(db, lead)
    return True

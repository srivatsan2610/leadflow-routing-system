"""Load FAKE demo data. Run from backend/:  python ../db/seed.py"""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

from app.database import Base, SessionLocal, engine  # noqa: E402
from app.models import Advisor, Lead  # noqa: E402
from app.schemas import PRODUCTS  # noqa: E402
from app.services.routing import auto_assign  # noqa: E402

random.seed(7)
Base.metadata.create_all(engine)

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

with SessionLocal() as db:
    if db.query(Advisor).count():
        sys.exit("Database already has data; skipping seed.")
    for name, states, specs, cap in ADVISORS:
        db.add(Advisor(name=name, email=f"{name.split()[0].lower()}@example.com",
                       states=states, specializations=specs, max_capacity=cap))
    db.commit()
    statuses = ["New"] * 4 + ["Contacted"] * 3 + ["Qualified"] * 2 + ["Converted", "Lost"]
    for i in range(40):
        f, l = random.choice(FIRST), random.choice(LAST)
        lead = Lead(name=f"{f} {l}", email=f"{f}.{l}{i}@example.com".lower(),
                    phone=f"555-01{i:02d}", state=random.choice(STATES),
                    product_interest=random.choice(PRODUCTS), status=random.choice(statuses))
        db.add(lead)
        db.commit()
        auto_assign(db, lead)
    print("Seeded fake advisors and leads.")

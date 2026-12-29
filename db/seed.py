"""Load FAKE demo data. Run from backend/:  python ../db/seed.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

from app.database import Base, SessionLocal, engine  # noqa: E402
from app.seed import seed_if_empty  # noqa: E402

Base.metadata.create_all(engine)
with SessionLocal() as db:
    print("Seeded fake advisors and leads." if seed_if_empty(db) else "Database already has data; skipping seed.")

from fastapi import FastAPI

from . import models  # noqa: F401  (register tables)
from .database import Base, engine
from .routes import advisors, assignments, dashboard, leads
from .schemas import PRODUCTS

app = FastAPI(title="LeadFlow Routing API", version="1.0.0")


@app.on_event("startup")
def create_tables():
    Base.metadata.create_all(engine)


@app.get("/health", tags=["meta"])
def health():
    return {"status": "ok"}


@app.get("/products", tags=["meta"])
def products():
    return PRODUCTS


for r in (leads.router, advisors.router, assignments.router, dashboard.router):
    app.include_router(r)

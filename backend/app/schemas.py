from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

LeadStatus = Literal["New", "Contacted", "Qualified", "Converted", "Lost"]
PRODUCTS = ["Life Insurance", "Annuities", "Disability", "Retirement Plans"]


def _state(v: str) -> str:
    v = v.strip().upper()
    if len(v) != 2 or not v.isalpha():
        raise ValueError("state must be a 2-letter code")
    return v


class LeadCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    email: EmailStr
    phone: str | None = None
    state: str
    product_interest: str
    notes: str | None = None
    _s = field_validator("state")(_state)


class LeadUpdate(BaseModel):
    name: str | None = None
    email: EmailStr | None = None
    phone: str | None = None
    state: str | None = None
    product_interest: str | None = None
    status: LeadStatus | None = None
    notes: str | None = None

    @field_validator("state")
    @classmethod
    def _s(cls, v):
        return _state(v) if v else v


class LeadOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    email: str
    phone: str | None
    state: str
    product_interest: str
    status: str
    notes: str | None
    created_at: datetime
    advisor_id: int | None = None
    advisor_name: str | None = None


class AdvisorCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    email: EmailStr
    states: list[str] = Field(min_length=1)
    specializations: list[str] = Field(min_length=1)
    max_capacity: int = Field(default=10, ge=1, le=100)

    @field_validator("states")
    @classmethod
    def _states(cls, v):
        return [_state(s) for s in v]


class AdvisorUpdate(BaseModel):
    name: str | None = None
    states: list[str] | None = None
    specializations: list[str] | None = None
    max_capacity: int | None = Field(default=None, ge=1, le=100)
    is_active: bool | None = None

    @field_validator("states")
    @classmethod
    def _states(cls, v):
        return [_state(s) for s in v] if v else v


class AdvisorOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    email: str
    states: list[str]
    specializations: list[str]
    max_capacity: int
    is_active: bool
    workload: int = 0


class ReassignIn(BaseModel):
    advisor_id: int
    reason: str = Field(default="Manual reassignment", max_length=500)


class ClaimIn(BaseModel):
    advisor_id: int


class AssignmentOut(BaseModel):
    lead_id: int
    lead_name: str
    advisor_id: int
    advisor_name: str
    method: str
    reason: str
    assigned_at: datetime


class HistoryOut(BaseModel):
    id: int
    lead_id: int
    from_advisor: str | None
    to_advisor: str
    method: str
    reason: str
    changed_at: datetime

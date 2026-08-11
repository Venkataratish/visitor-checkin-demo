"""Pydantic schemas validate REST API input and shape its output."""
from datetime import date, datetime
from pydantic import BaseModel, ConfigDict, EmailStr, Field

class VisitorCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    phone: str = Field(min_length=7, max_length=30)
    company: str = Field(min_length=2, max_length=120)

class VisitorOut(VisitorCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime
    updated_at: datetime

class HostOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    email: str
    department: str
    active: bool

class BusinessOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    active: bool

class VisitCreate(BaseModel):
    visitor_id: int
    host_id: int
    business_id: int
    purpose: str = Field(min_length=2, max_length=80)

class VisitOut(BaseModel):
    id: str
    purpose: str
    visit_date: date
    check_in_time: datetime
    visit_status: str
    visitor: VisitorOut
    host: HostOut
    business: BusinessOut

class DashboardStats(BaseModel):
    total_visitors: int
    todays_visits: int


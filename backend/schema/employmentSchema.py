from pydantic import BaseModel
from typing import Optional
from datetime import datetime

# class EmploymentBase(BaseModel):
#     student_id: str
#     employment_open_date: Optional[datetime] = None
#     offer_date: Optional[datetime] = None
#     company_name: Optional[str] = None
#     salary: Optional[int] = None
class EmploymentBase(BaseModel):
    student_id: str
    employment_open_date: datetime = None
    offer_date: datetime = None
    company_name: str = None
    salary: int = None

class EmploymentCreate(EmploymentBase):
    pass

class EmploymentUpdate(BaseModel):
    employment_open_date: Optional[datetime] = None
    offer_date: Optional[datetime] = None
    company_name: Optional[str] = None
    salary: Optional[int] = None

class EmploymentResponse(EmploymentBase):
    id: int
    create_time: datetime
    update_time: datetime

    class Config:
        from_attributes = True

class EmploymentResponseDelete(BaseModel):
    code: int
    message: str

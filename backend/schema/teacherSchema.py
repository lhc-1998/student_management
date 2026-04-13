from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime

class TeacherBase(BaseModel):
    teacher_id: str
    name: str
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    role: int # 1-授课老师/2-班主任/3-顾问

class TeacherCreate(TeacherBase):
    pass

class TeacherUpdate(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    role: Optional[int] = None

class TeacherResponse(TeacherBase):
    # id: int
    # create_time: datetime
    # update_time: datetime
    role_name: Optional[str] = None

    class Config:
        from_attributes = True

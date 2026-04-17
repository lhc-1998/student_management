from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class CourseBase(BaseModel):
    course_id: str
    course_name: str

class CourseCreate(CourseBase):
    pass

class CourseUpdate(BaseModel):
    course_name: Optional[str] = None

class CourseResponse(CourseBase):
    pass

    class Config:
        from_attributes = True

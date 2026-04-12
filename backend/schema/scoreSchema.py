from pydantic import BaseModel, field_validator
from typing import Optional
from datetime import datetime
from decimal import Decimal

class ScoreBase(BaseModel):
    student_id: str
    course_id: str
    exam_sequence: Optional[str] = None
    score: Optional[Decimal] = None

class ScoreCreate(ScoreBase):
    pass

class ScoreUpdate(BaseModel):
    exam_sequence: Optional[str] = None
    score: Optional[Decimal] = None

class ScoreResponse(ScoreBase):
    id: int
    create_time: str
    update_time: str

    @field_validator('create_time', 'update_time', mode='before')
    @classmethod
    def format_datetime(cls, v):
        if isinstance(v, datetime):
            return v.strftime('%Y-%m-%d %H:%M:%S')
        return v

    class Config:
        from_attributes = True

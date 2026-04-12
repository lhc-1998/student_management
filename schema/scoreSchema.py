from pydantic import BaseModel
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
    create_time: datetime
    update_time: datetime

    class Config:
        from_attributes = True

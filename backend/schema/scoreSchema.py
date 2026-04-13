from pydantic import BaseModel, field_validator, Field
from typing import Optional
from datetime import datetime
from decimal import Decimal

class ScoreBase(BaseModel):
    student_id: str
    course_id: str
    exam_sequence: Optional[str] = None
    score: Optional[Decimal] = Field(None,ge=0,le=100)

class ScoreCreate(ScoreBase):
    pass

class ScoreUpdate(BaseModel):
    student_id: str
    course_id: str
    exam_sequence: Optional[str] = None
    score: Optional[Decimal] = Field(None,ge=0,le=100)

class ScoreResponse(ScoreBase):
    id: int

    class Config:
        from_attributes = True

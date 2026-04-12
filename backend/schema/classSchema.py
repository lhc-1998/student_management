from pydantic import BaseModel, Field
from typing import Optional
from datetime import date

# 定义最基础的字段
class ClassBase(BaseModel):
    class_id: str
    class_name: str

# 班级创建/查询的基础字段
class ClassInfoBase(ClassBase):
    teacher_id: str
    start_date: Optional[date] = None

class ClassCreate(ClassInfoBase):
    pass

class ClassUpdate(BaseModel):
    teacher_id: Optional[str] = None
    class_name: Optional[str] = None
    start_date: Optional[date] = None

class ClassResponse(ClassInfoBase):
    teacher_name: Optional[str] = None

    class Config:
        from_attributes = True

# 统计信息的响应模型
class ClassStatsResponse(ClassBase):
    total_students: int = 0
    male_count: int = Field(default=0, description="男生人数")
    female_count: int = Field(default=0, description="女生人数")

    class Config:
        from_attributes = True

from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class ClassCourseBase(BaseModel):
    class_id: str = Field(..., description="班级ID")
    course_id: str = Field(..., description="课程ID")
    teacher_id: str = Field(..., description="授课老师ID")
    start_time: Optional[datetime] = Field(None, description="课程开始时间")
    end_time: Optional[datetime] = Field(None, description="课程结束时间")


class ClassCourseCreate(ClassCourseBase):
    pass


class ClassCourseUpdate(BaseModel):
    class_id: Optional[str] = Field(None, description="班级ID")
    course_id: Optional[str] = Field(None, description="课程ID")
    teacher_id: Optional[str] = Field(None, description="授课老师ID")
    start_time: Optional[datetime] = Field(None, description="课程开始时间")
    end_time: Optional[datetime] = Field(None, description="课程结束时间")


class ClassCourseResponse(ClassCourseBase):
    teacher_name: Optional[str] = Field(None, description="授课老师姓名")
    course_name: Optional[str] = Field(None, description="课程名称")

    class Config:
        from_attributes = True


class ClassCourseFilter(BaseModel):
    """班级课程关联查询过滤器"""
    class_id: Optional[str] = Field(None, description="班级ID")
    course_id: Optional[str] = Field(None, description="课程ID")
    teacher_id: Optional[str] = Field(None, description="授课老师ID")


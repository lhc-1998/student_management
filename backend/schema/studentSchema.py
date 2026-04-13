from pydantic import BaseModel, Field
from datetime import date, datetime
from typing import Optional

class StudentBase(BaseModel):
    student_id: str = Field(..., description="学生学号")
    name: str = Field(..., description="学生姓名")
    class_id: str = Field(..., description="班级 ID")
    advisor_id: Optional[str] = Field(None, description="顾问教师 ID")
    age: int = Field(..., description="年龄")
    gender: str = Field(..., description="性别", pattern="^[男女]$" )
    hometown: Optional[str] = Field(None, description="籍贯")
    school: Optional[str] = Field(None, description="毕业院校")
    major: Optional[str] = Field(None, description="专业")
    enrollment_date: Optional[date] = Field(None, description="入学日期")
    graduation_date: Optional[date] = Field(None, description="毕业日期")
    education: Optional[str] = Field(None, description="学历")

class StudentCreate(StudentBase):
    pass

class StudentUpdate(BaseModel):
    name: Optional[str] = None
    class_id: Optional[str] = None
    advisor_id: Optional[str] = None
    age: Optional[int] = None
    gender: Optional[str] = Field(None, description="性别",pattern="^[男女]$")
    hometown: Optional[str] = None
    school: Optional[str] = None
    major: Optional[str] = None
    enrollment_date: Optional[date] = None
    graduation_date: Optional[date] = None
    education: Optional[str] = None



class StudentResponse(StudentBase):
    class_name: Optional[str] = Field(None, description="班级名称")
    advisor_name: Optional[str] = Field(None, description="顾问教师姓名")

    class Config:
        from_attributes = True

class StudentUpdateResponse(StudentUpdate):
    class_name: Optional[str] = Field(None, description="班级名称")
    advisor_name: Optional[str] = Field(None, description="顾问教师姓名")

    class Config:
        from_attributes = True


class StudentQuery(BaseModel):
    student_id: Optional[str] = None
    class_id: Optional[str] = None
    name: Optional[str] = None
    min_age: Optional[int] = Field(None, description="最小年龄")
    max_age: Optional[int] = Field(None, description="最大年龄")


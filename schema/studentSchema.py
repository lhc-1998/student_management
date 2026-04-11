from pydantic import BaseModel, Field
from datetime import date
from typing import Optional

class StudentCreate(BaseModel):
    student_id: str = Field(..., description="学生ID", min_length=1, max_length=50)
    class_id: str = Field(..., description="班级ID", min_length=1, max_length=50)
    name: str = Field(..., description="学生姓名", min_length=1, max_length=100)
    native_place: Optional[str] = Field(None, description="籍贯", max_length=100)
    graduate_school: Optional[str] = Field(None, description="毕业院校", max_length=255)
    major: Optional[str] = Field(None, description="专业", max_length=100)
    enrollment_date: Optional[date] = Field(None, description="入学时间")
    graduation_date: Optional[date] = Field(None, description="毕业时间")
    education_level: Optional[str] = Field(None, description="学历", max_length=50)
    age: Optional[int] = Field(None, description="年龄", ge=0, le=100)
    gender: Optional[str] = Field(None, description="性别", max_length=10)

class StudentUpdata(BaseModel):
    # student_id: str = Field(..., description="学生ID", min_length=1, max_length=50)
    class_id: str = Field(..., description="班级ID", min_length=1, max_length=50)
    name: str = Field(..., description="学生姓名", min_length=1, max_length=100)
    native_place: Optional[str] = Field(None, description="籍贯", max_length=100)
    graduate_school: Optional[str] = Field(None, description="毕业院校", max_length=255)
    major: Optional[str] = Field(None, description="专业", max_length=100)
    enrollment_date: Optional[date] = Field(None, description="入学时间")
    graduation_date: Optional[date] = Field(None, description="毕业时间")
    education_level: Optional[str] = Field(None, description="学历", max_length=50)
    age: Optional[int] = Field(None, description="年龄", ge=0, le=100)
    gender: Optional[str] = Field(None, description="性别", max_length=10)

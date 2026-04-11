"""
课程信息表
"""
from sqlalchemy import Column, Integer, String, DateTime, UniqueConstraint, Index
from model.baseSqlModel import BaseModel

class CourseInfo(BaseModel):
    __tablename__ = "course_info"

    id = Column(Integer, primary_key=True, index=True,autoincrement=True,comment="自增主键")
    course_id = Column(String(50), unique=True, nullable=False, comment="课程id")
    course_name = Column(String(50), nullable=False, comment="课程名称")



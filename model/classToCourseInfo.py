"""
班级-课程 关联表
"""
from sqlalchemy import Column, Integer, String, DateTime
from model.baseSqlModel import BaseModel

class ClassCourse(BaseModel):
    __tablename__ = "class_course"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True, comment="自增主键")
    class_id = Column(String(50), nullable=False, comment="班级ID")
    course_id = Column(String(50), nullable=False, comment="课程ID")
    teacher_id = Column(String(50), nullable=False, comment="授课老师ID")
    start_time = Column(DateTime, comment="课程开始时间")
    end_time = Column(DateTime, comment="课程结束时间")

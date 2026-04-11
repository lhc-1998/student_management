"""
课程信息表
"""
from sqlalchemy import Column, Integer, String, DateTime, UniqueConstraint, Index
from model.baseSqlModel import BaseModel


class CourseInfo(BaseModel):
    __tablename__ = "course_info"

    id = Column(Integer, primary_key=True, autoincrement=True, comment="数据库唯一ID")
    course_id = Column(String(50), nullable=False, unique=True, index=True, comment="课程业务编号")
    course_name = Column(String(50), nullable=False, index=True, comment="课程名称")
    class_id = Column(String(50), nullable=False, index=True, comment="班级ID")
    class_name = Column(String(50), nullable=False, index=True, comment="班级名称")
    start_time = Column(DateTime, comment="课程开始时间")
    end_time = Column(DateTime, comment="课程结束时间")

    __table_args__ = (
        UniqueConstraint('course_id', name='uq_course_id'),
        Index('idx_course_id', 'course_id'),
        Index('idx_course_name', 'course_name'),
        Index('idx_class_id', 'class_id'),
        Index('idx_class_name', 'class_name'),
        Index('idx_is_deleted', 'is_deleted'),
    )

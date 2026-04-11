"""
学生成绩表
"""
from sqlalchemy import Column, Integer, String, Float, Index
from model.baseSqlModel import BaseModel


class GradeReport(BaseModel):
    __tablename__ = "grade_report"

    id = Column(Integer, primary_key=True, autoincrement=True, comment="自增主键")
    course_id = Column(String(50), nullable=False, comment="课程ID")
    course_name = Column(String(50), nullable=False, comment="课程名称")
    student_id = Column(String(50), nullable=False, comment="学生ID")
    name = Column(String(50), nullable=False, index=True, comment="学生姓名")
    exam_sequence = Column(Integer, nullable=False, comment="考核次序")
    score = Column(Float, comment="成绩")

    __table_args__ = (
        Index('idx_name', 'name'),
        Index('idx_is_deleted', 'is_deleted'),
    )

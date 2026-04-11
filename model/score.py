"""
学生成绩表
"""
from sqlalchemy import Column, Integer, String, Index, DECIMAL
from model.baseSqlModel import BaseModel

class GradeReport(BaseModel):
    __tablename__ = "grade_report"

    id = Column(Integer, primary_key=True, index=True,autoincrement=True,comment="自增主键")
    student_id = Column(String(50), nullable=False, comment="学生ID")
    course_id = Column(String(50), nullable=False, comment="课程ID")
    exam_sequence = Column(String(20), comment="考核序次")
    score = Column(DECIMAL(5,2), comment="成绩")


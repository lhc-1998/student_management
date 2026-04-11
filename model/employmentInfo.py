"""
学生就业信息表
"""
from sqlalchemy import Column, Integer, String, Index, DateTime
from model.baseSqlModel import BaseModel

class EmploymentInfo(BaseModel):
    __tablename__ = "employment_info"

    id = Column(Integer, primary_key=True, index=True,autoincrement=True,comment="自增主键")
    student_id = Column(String(50), nullable=False, unique=True, comment="学生ID")
    employment_open_date = Column(DateTime, comment="简历开放时间")
    offer_date = Column(DateTime, comment="Offer下发时间")
    company_name = Column(String(100), comment="就业公司")
    salary = Column(Integer, comment="薪资")

    __table_args__ = (
        Index('idx_student_id', 'student_id'),
        Index('idx_name', 'name'),
        Index('idx_is_deleted', 'is_deleted'),
    )

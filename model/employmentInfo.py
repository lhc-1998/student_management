"""
就业信息表
"""
from sqlalchemy import Column, Integer, String, Date, DECIMAL, ForeignKey, Index
from model.baseSqlModel import BaseModel


class EmploymentInfo(BaseModel):
    __tablename__ = "employment_info"

    id = Column(Integer, primary_key=True, autoincrement=True, comment="自增主键")
    student_id = Column(String(50), nullable=False, index=True, comment="学生ID")
    name = Column(String(50), index=True, comment="学生姓名")
    employment_open_date = Column(Date, comment="简历开放时间")
    offer_date = Column(Date, comment="Offer下发时间")
    company_name = Column(String(200), nullable=False, comment="就业公司名称")
    salary = Column(DECIMAL(20, 4), comment="就业薪资")

    __table_args__ = (
        Index('idx_student_id', 'student_id'),
        Index('idx_name', 'name'),
        Index('idx_is_deleted', 'is_deleted'),
    )

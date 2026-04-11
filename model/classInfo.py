"""
班级信息表
"""
from sqlalchemy import Column, Integer, String, UniqueConstraint, Index, Date
from model.baseSqlModel import BaseModel

class ClassesInfo(BaseModel):
    __tablename__ = "class_info"

    id = Column(Integer, primary_key=True, index=True,autoincrement=True,comment="自增主键")
    class_id = Column(String(50), unique=True, nullable=False, comment="班级ID")
    teacher_id = Column(String(50), nullable=False, comment="班主任ID")
    class_name = Column(String(50), nullable=False, comment="班级名称")
    start_date = Column(Date, comment="开班时间")



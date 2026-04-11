"""
班级信息表
"""
from sqlalchemy import Column, Integer, String, UniqueConstraint, Index, DateTime
from model.baseSqlModel import BaseModel


class ClassesInfo(BaseModel):
    __tablename__ = "class_info"

    id = Column(Integer, primary_key=True, autoincrement=True, comment="自增主键")
    class_id = Column(String(50), nullable=False, unique=True, index=True, comment="班级ID")
    teacher_id = Column(String(50), nullable=False, index=True, comment="老师ID")
    class_name = Column(String(50), nullable=False, index=True, comment="班级名称")
    start_date = Column(DateTime, nullable=False, comment="开班时间")

    __table_args__ = (
        UniqueConstraint('class_id', name='uq_class_id'),
        Index('idx_class_id', 'class_id'),
        Index('idx_teacher_id', 'teacher_id'),
        Index('idx_class_name', 'class_name'),
    )

"""
教师信息表
"""
from sqlalchemy import Column, Integer, String, UniqueConstraint, Index
from model.baseSqlModel import BaseModel

class TeacherInfo(BaseModel):
    __tablename__ = "teacher_info"

    id = Column(Integer, primary_key=True, autoincrement=True, comment="自增主键")
    teacher_id = Column(String(50), nullable=False, unique=True, index=True, comment="老师ID")
    name = Column(String(100), nullable=False, index=True, comment="老师姓名")
    phone = Column(String(20), comment="联系电话")
    email = Column(String(100), unique=True, index=True, comment="邮箱")
    job = Column(String(50), comment="老师类型，授课老师/班主任/顾问")

    __table_args__ = (
        UniqueConstraint('teacher_id', name='uq_teacher_id'),
        UniqueConstraint('email', name='uq_email'),
        Index('idx_teacher_id', 'teacher_id'),
        Index('idx_name', 'name'),
        Index('idx_email', 'email'),
    )

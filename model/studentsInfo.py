"""
学生信息表
"""
from sqlalchemy import Column, Integer, String, UniqueConstraint, Index, Date
from model.baseSqlModel import BaseModel


class StudentsInfo(BaseModel):
    __tablename__ = "student_info"

    id = Column(Integer, primary_key=True, autoincrement=True, comment="自增主键")
    student_id = Column(String(50), nullable=False, unique=True, comment="学生ID")
    class_id = Column(String(50), nullable=False, index=True, comment="所属班级ID")
    name = Column(String(50), nullable=False, index=True, comment="学生姓名")
    consultant_id = Column(String(50), nullable=False, index=True, comment="顾问老师id")
    age = Column(Integer, comment="年龄")
    gender = Column(String(10), comment="性别")
    hometown = Column(String(200), comment="籍贯")
    school = Column(String(200), comment="毕业院校")
    major = Column(String(100), comment="专业")
    enrollment_date = Column(Date, comment="入学时间")
    graduation_date = Column(Date, comment="毕业时间")
    education = Column(String(20), comment="学历")

    __table_args__ = (
        UniqueConstraint('student_id', name='uq_student_id'),
        Index('idx_class_id', 'class_id'),
        Index('idx_name', 'name'),
    )
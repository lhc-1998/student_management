"""
学生信息表
"""
from sqlalchemy import Column, Integer, String, UniqueConstraint, Index, Date
from model.baseSqlModel import BaseModel

class StudentsInfo(BaseModel):
    __tablename__ = "student_info"

    id = Column(Integer, primary_key=True, index=True,autoincrement=True,comment="自增主键")
    student_id = Column(String(50), unique=True, nullable=False, comment="学生ID")
    class_id = Column(String(50), nullable=False, comment="所属班级ID")
    advisor_id = Column(String(50), comment="顾问老师ID")
    name = Column(String(50), nullable=False, comment="学生姓名")
    age = Column(Integer, comment="年龄")
    gender = Column(String(10), comment="性别")
    hometown = Column(String(100), comment="籍贯")
    school = Column(String(100), comment="毕业院校")
    major = Column(String(50), comment="专业")
    enrollment_date = Column(Date, comment="入学时间")
    graduation_date = Column(Date, comment="毕业时间")
    education = Column(String(20), comment="学历")


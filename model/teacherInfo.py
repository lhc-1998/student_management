"""
教师信息表
"""
from sqlalchemy import Column, Integer, String, UniqueConstraint, Index
from model.baseSqlModel import BaseModel

class TeacherInfo(BaseModel):
    __tablename__ = "teacher_info"

    id = Column(Integer, primary_key=True, index=True,autoincrement=True,comment="自增主键")
    teacher_id = Column(String(50), unique=True, nullable=False, comment="老师ID")
    name = Column(String(50), nullable=False, comment="老师姓名")
    phone = Column(String(20), comment="联系电话")
    email = Column(String(50), comment="邮箱")
    role = Column(Integer, nullable=False, comment="身份：1-授课老师/2-班主任/3-顾问")



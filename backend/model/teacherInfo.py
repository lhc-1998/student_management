"""
教师信息表
"""
from sqlalchemy import Column, Integer, String, UniqueConstraint, Index
from model.baseInfo import BaseModel
from enum import Enum

class TeacherRole(Enum):
    """教师角色枚举"""
    TEACHING_TEACHER = (1, "授课老师")
    CLASS_ADVISOR = (2, "班主任")
    CONSULTANT = (3, "顾问")
    
    def __init__(self, code, display_name):
        self.code = code
        self.display_name = display_name
    
    @classmethod
    def get_name_by_code(cls, code):
        """根据代码获取角色名称"""
        for role in cls:
            if role.code == code:
                return role.display_name
        return None

class TeacherInfo(BaseModel):
    __tablename__ = "teacher_info"

    id = Column(Integer, primary_key=True, index=True,autoincrement=True,comment="自增主键")
    teacher_id = Column(String(50), unique=True, nullable=False, comment="老师ID")
    name = Column(String(50), nullable=False, comment="老师姓名")
    phone = Column(String(20), comment="联系电话")
    email = Column(String(50), comment="邮箱")
    role = Column(Integer, nullable=False, comment="身份：1-授课老师/2-班主任/3-顾问")



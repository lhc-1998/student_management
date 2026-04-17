"""
教师Service层 - 负责业务逻辑处理和参数验证
"""
from sqlalchemy.orm import Session
from dao import teacherDao
from model.teacherInfo import TeacherRole
from schema.teacherSchema import TeacherCreate, TeacherUpdate


class TeacherService:
    """教师业务逻辑处理"""

    @staticmethod
    def add_role_name(teacher):
        """为教师对象添加角色名称"""
        if teacher:
            teacher.role_name = TeacherRole.get_name_by_code(teacher.role)
        return teacher

    @staticmethod
    def get_teachers_list(db: Session, skip: int = 0, limit: int = 10, role: int = None):
        """获取教师列表，添加角色名称"""
        if role:
            teachers = teacherDao.get_teachers_by_role(role, db)
        else:
            teachers = teacherDao.get_teachers(skip, limit, db)
        # 移除DAO中已添加的角色名称逻辑
        return [TeacherService.add_role_name(teacher) for teacher in teachers]

    @staticmethod
    def get_teacher_by_id(db: Session, teacher_id: str):
        """根据教师ID获取教师信息"""
        teacher = teacherDao.get_teacher_by_teacher_id(teacher_id, db)
        return TeacherService.add_role_name(teacher)

    @staticmethod
    def create_teacher(db: Session, teacher: TeacherCreate):
        """创建教师"""
        # 检查工号是否已存在
        exist = teacherDao.get_teacher_by_teacher_id(teacher.teacher_id, db)
        if exist:
            raise ValueError("该工号已存在")

        # 验证角色是否有效
        valid_roles = [1, 2, 3]  # 授课老师、班主任、顾问
        if teacher.role not in valid_roles:
            raise ValueError("教师角色无效，必须是1(授课老师)、2(班主任)或3(顾问)")

        return teacherDao.create_teacher(teacher, db)

    @staticmethod
    def update_teacher_info(db: Session, teacher_id: str, teacher: TeacherUpdate):
        """更新教师信息"""
        # 验证角色是否有效
        update_data = teacher.model_dump(exclude_unset=True)
        if 'role' in update_data:
            valid_roles = [1, 2, 3]
            if update_data['role'] not in valid_roles:
                raise ValueError("教师角色无效，必须是1(授课老师)、2(班主任)或3(顾问)")

        updated_teacher = teacherDao.update_teacher(teacher_id, teacher, db)
        if not updated_teacher:
            raise ValueError("教师不存在")
        return TeacherService.add_role_name(updated_teacher)

    @staticmethod
    def delete_teacher(db: Session, teacher_id: str):
        """删除教师（逻辑删除）"""
        result = teacherDao.delete_teacher(teacher_id, db)
        if not result:
            raise ValueError("教师不存在")
        return result

    @staticmethod
    def get_teacher_with_class_info(db: Session, teacher_id: str):
        """获取教师及其代班信息"""
        result = teacherDao.get_teacher_with_substitute(teacher_id, db)
        if result:
            teacher, cls = result
            # 为教师添加角色名称
            teacher = TeacherService.add_role_name(teacher)
            return teacher, cls
        return None, None

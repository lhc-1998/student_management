"""
班级Service层 - 负责业务逻辑处理和参数验证
"""
from sqlalchemy.orm import Session
from dao import classDao
from model.teacherInfo import TeacherInfo
from schema.classSchema import ClassCreate, ClassUpdate


class ClassService:
    """班级业务逻辑处理"""

    @staticmethod
    def add_teacher_name(db: Session, cls):
        """为班级对象添加班主任姓名"""
        if not cls:
            return cls
        if cls.teacher_id:
            teacher = db.query(TeacherInfo).filter(
                TeacherInfo.teacher_id == cls.teacher_id,
                TeacherInfo.is_deleted == 0
            ).first()
            if teacher:
                cls.teacher_name = teacher.name
            else:
                cls.teacher_name = None
        else:
            cls.teacher_name = None
        return cls

    @staticmethod
    def get_classes_list(db: Session, skip: int = 0, limit: int = 100):
        """获取班级列表，添加班主任姓名"""
        classes = classDao.get_classes(db, skip=skip, limit=limit)
        # 移除DAO中已添加的教师姓名逻辑，在Service层统一处理
        # DAO只负责纯数据库查询
        return [ClassService.add_teacher_name(db, cls) for cls in classes]

    @staticmethod
    def get_class_by_id(db: Session, class_id: str):
        """根据班级ID获取班级信息"""
        cls = classDao.get_class_by_id(db, class_id)
        # 移除DAO中已添加的教师姓名逻辑
        return ClassService.add_teacher_name(db, cls)

    @staticmethod
    def create_class(db: Session, class_in: ClassCreate):
        """创建班级"""
        # 这里可以添加业务验证逻辑，例如验证教师是否存在
        if class_in.teacher_id:
            teacher = db.query(TeacherInfo).filter(
                TeacherInfo.teacher_id == class_in.teacher_id,
                TeacherInfo.is_deleted == 0
            ).first()
            if not teacher:
                raise ValueError("教师ID不存在")

        return classDao.create_class(db=db, class_in=class_in)

    @staticmethod
    def update_class_info(db: Session, class_id: str, class_in: ClassUpdate):
        """更新班级信息"""
        db_class = classDao.get_class_by_id(db, class_id)
        if not db_class:
            raise ValueError("班级不存在")

        # 验证教师ID
        update_data = class_in.model_dump(exclude_unset=True)
        if 'teacher_id' in update_data:
            teacher = db.query(TeacherInfo).filter(
                TeacherInfo.teacher_id == update_data['teacher_id'],
                TeacherInfo.is_deleted == 0
            ).first()
            if not teacher:
                raise ValueError("教师ID不存在")

        return classDao.update_class(db=db, db_class=db_class, class_in=class_in)

    @staticmethod
    def delete_class(db: Session, class_id: str):
        """删除班级（逻辑删除）"""
        db_class = classDao.get_class_by_id(db, class_id)
        if not db_class:
            raise ValueError("班级不存在")
        return classDao.delete_class(db=db, db_class=db_class)

    @staticmethod
    def get_class_statistics(db: Session):
        """获取班级统计数据"""
        return classDao.get_class_stats(db)

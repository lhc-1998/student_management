from typing import List

from sqlalchemy.orm import Session
from sqlalchemy import func, case
from model.classInfo import ClassesInfo
from model.studentsInfo import StudentsInfo
from model.teacherInfo import TeacherInfo
from schema.classSchema import ClassCreate, ClassUpdate


def get_classes(db: Session, skip: int = 0, limit: int = 100):
    # 关联查询班级和老师信息
    classes = db.query(ClassesInfo).filter(ClassesInfo.is_deleted == 0).offset(skip).limit(limit).all()
    # 为每个班级添加老师名字
    for cls in classes:
        if cls.teacher_id:
            teacher = db.query(TeacherInfo).filter(TeacherInfo.teacher_id == cls.teacher_id,
                                                   TeacherInfo.is_deleted == 0).first()
            if teacher:
                cls.teacher_name = teacher.name
            else:
                cls.teacher_name = None
        else:
            cls.teacher_name = None
    return classes


def get_class_by_id(db: Session, class_id: str):
    # 获取班级信息
    cls = db.query(ClassesInfo).filter(ClassesInfo.class_id == class_id, ClassesInfo.is_deleted == 0).first()
    # 添加老师名字
    if cls and cls.teacher_id:
        teacher = db.query(TeacherInfo).filter(TeacherInfo.teacher_id == cls.teacher_id, TeacherInfo.is_deleted == 0).first()
        if teacher:
            cls.teacher_name = teacher.name
        else:
            cls.teacher_name = None
    return cls


def create_class(db: Session, class_in: ClassCreate) -> ClassesInfo:
    db_class = ClassesInfo(**class_in.model_dump())
    db.add(db_class)
    db.commit()
    db.refresh(db_class)
    return db_class


def update_class(db: Session, db_class: ClassesInfo, class_in: ClassUpdate):
    update_data = class_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_class, field, value)
    db.commit()
    db.refresh(db_class)
    return db_class

def delete_class(db: Session, db_class: ClassesInfo) -> ClassesInfo:
    db_class.is_deleted = 1
    db.commit()
    db.refresh(db_class)
    return db_class


def get_class_stats(db: Session) -> List:
    """
    统计每个班级的总人数、男生人数、女生人数
    """
    # 使用 outerjoin 保证没有学生的班级也会显示在统计中
    # 同时过滤掉已逻辑删除的学生和班级
    query = db.query(
        ClassesInfo.class_id,
        ClassesInfo.class_name,
        func.count(StudentsInfo.id).label("total_students"),
        func.sum(case((StudentsInfo.gender == '男', 1), else_=0)).label("male_count"),
        func.sum(case((StudentsInfo.gender == '女', 1), else_=0)).label("female_count")
    ).outerjoin(
        StudentsInfo,
        (ClassesInfo.class_id == StudentsInfo.class_id) & (StudentsInfo.is_deleted == 0)
    ).filter(
        ClassesInfo.is_deleted == 0
    ).group_by(
        ClassesInfo.class_id,
        ClassesInfo.class_name
    )

    return query.all()

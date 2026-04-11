from typing import List

from sqlalchemy.orm import Session
from sqlalchemy import func, case
from model.classInfo import ClassesInfo
from model.studentsInfo import StudentsInfo
from schema.classSchema import ClassCreate, ClassUpdate


def get_classes(db: Session, skip: int = 0, limit: int = 100):
    return db.query(ClassesInfo).filter(ClassesInfo.is_deleted == 0).offset(skip).limit(limit).all()


def get_class_by_id(db: Session, class_id: str):
    return db.query(ClassesInfo).filter(ClassesInfo.class_id == class_id, ClassesInfo.is_deleted == 0).first()


def create_class(db: Session, class_in: ClassCreate) -> ClassesInfo:
    try:
        db_class = ClassesInfo(**class_in.model_dump())
        db.add(db_class)
        db.commit()
        db.refresh(db_class)
        return db_class
    except Exception as e:
        print(e)
        db.rollback()
    finally:
        db.close()


def update_class(db: Session, db_class: ClassesInfo, class_in: ClassUpdate):
    try:
        update_data = class_in.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_class, field, value)
        db.commit()
        db.refresh(db_class)
        return db_class
    except Exception as e:
        print(e)
        db.rollback()
    finally:
        db.close()

def delete_class(db: Session, db_class: ClassesInfo) -> ClassesInfo:
    try:
        db_class.is_deleted = 1
        db.commit()
        db.refresh(db_class)
        return db_class
    except Exception as e:
        print(e)
        db.rollback()
    finally:
        db.close()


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

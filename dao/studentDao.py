from model.studentsInfo import StudentsInfo
from sqlalchemy.orm import Session
from typing import List, Optional
from schema.studentSchema import StudentCreate, StudentUpdate

"""
获取学生列表，支持分页
"""
def get_students(db: Session, skip: int = 0, limit: int = 10):
    return db.query(StudentsInfo).filter(StudentsInfo.is_deleted == 0).offset(skip).limit(limit).all()


# 查询单个（通过学生学号 student_id）
def get_stu_by_stuid(db: Session, student_id: str):
    return db.query(StudentsInfo).filter(StudentsInfo.student_id == student_id, StudentsInfo.is_deleted == 0).first()

# 创建学生
def create_student(db: Session, student_in: StudentCreate):
    try:
        db_student = StudentsInfo(**student_in.model_dump())
        db.add(db_student)
        db.commit()
        db.refresh(db_student)
        return db_student
    except Exception as e:
        print(e)
        db.rollback()
    finally:
        db.close()

# 修改学生
def update_student(db: Session, db_student: StudentsInfo, student_in: StudentUpdate) -> StudentsInfo:
    try:
        update_data = student_in.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_student, field, value)
        db.commit()
        db.refresh(db_student)
        return db_student
    except Exception as e:
        print(e)
        db.rollback()
    finally:
        db.close()

# 删除学生（逻辑删除）
def delete_student(db: Session, db_student: StudentsInfo) -> StudentsInfo:
    try:
        db_student.is_deleted = 1
        db.commit()
        db.refresh(db_student)
        return db_student
    except Exception as e:
        print(e)
        db.rollback()
    finally:
        db.close()

def query_students(db, filters: dict = None):
    query = db.query(StudentsInfo).filter(StudentsInfo.is_deleted == 0)

    if filters:
        if filters.get('student_id'):
            query = query.filter(StudentsInfo.student_id == filters['student_id'])
        if filters.get('class_id'):
            query = query.filter(StudentsInfo.class_id == filters['class_id'])
        if filters.get('name'):
            query = query.filter(StudentsInfo.name.like(f"%{filters['name']}%"))

        # 年龄区间查询
        if filters.get('min_age') is not None:
            query = query.filter(StudentsInfo.age >= filters['min_age'])
        if filters.get('max_age') is not None:
            query = query.filter(StudentsInfo.age <= filters['max_age'])

    return query.all()
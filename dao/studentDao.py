from model.studentsInfo import StudentsInfo
from sqlalchemy.orm import Session


# 查询学生列表（分页）
def get_students(skip: int, limit: int, db: Session):
    return db.query(StudentsInfo).filter(StudentsInfo.is_deleted == 0).offset(skip).limit(limit).all()


# 查询单个学生
def get_student_by_id(student_id: int, db: Session):
    return db.query(StudentsInfo).filter(StudentsInfo.id == student_id, StudentsInfo.is_deleted == 0).first()


# 增加学生的方法
def create_student(student_data: dict, db: Session):
    new_student = StudentsInfo(**student_data)
    db.add(new_student)
    db.commit()
    db.refresh(new_student)
    return new_student


# 修改学生的方法
def update_student(student_id: int, student_data: dict, db: Session):
    student = db.query(StudentsInfo).filter(StudentsInfo.id == student_id, StudentsInfo.is_deleted == 0).first()
    if student:
        for key, value in student_data.items():
            if hasattr(student, key):
                setattr(student, key, value)
        db.commit()
        db.refresh(student)
    return student


# 删除学生的方法（逻辑删除）
def delete_student(student_id: int, db: Session):
    student = db.query(StudentsInfo).filter(StudentsInfo.id == student_id, StudentsInfo.is_deleted == 0).first()
    if student:
        student.is_deleted = 1
        db.commit()
    return student

from model.teacherInfo import TeacherInfo
from sqlalchemy.orm import Session
from schema.teacherSchema import TeacherCreate, TeacherUpdate

def get_teachers(skip: int, limit: int, db: Session):
    return db.query(TeacherInfo).filter(TeacherInfo.is_deleted == 0).offset(skip).limit(limit).all()

def get_teacher_by_id(id: int, db: Session):
    return db.query(TeacherInfo).filter(TeacherInfo.id == id, TeacherInfo.is_deleted == 0).first()

def get_teacher_by_teacher_id(teacher_id: str, db: Session):
    return db.query(TeacherInfo).filter(TeacherInfo.teacher_id == teacher_id, TeacherInfo.is_deleted == 0).first()

def create_teacher(teacher: TeacherCreate, db: Session):
    db_teacher = TeacherInfo(
        teacher_id=teacher.teacher_id,
        name=teacher.name,
        phone=teacher.phone,
        email=teacher.email,
        role=teacher.role
    )
    db.add(db_teacher)
    db.commit()
    db.refresh(db_teacher)
    return db_teacher

def update_teacher(id: int, teacher: TeacherUpdate, db: Session):
    db_teacher = get_teacher_by_id(id, db)
    if db_teacher:
        update_data = teacher.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_teacher, key, value)
        db.commit()
        db.refresh(db_teacher)
    return db_teacher

def delete_teacher(id: int, db: Session):
    db_teacher = get_teacher_by_id(id, db)
    if db_teacher:
        db_teacher.is_deleted = 1
        db.commit()
    return db_teacher

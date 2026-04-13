from model.classInfo import ClassesInfo
from model.teacherInfo import TeacherInfo, TeacherRole
from sqlalchemy.orm import Session
from schema.teacherSchema import TeacherCreate, TeacherUpdate, TeacherResponse

def _add_role_name(teacher):
    """为教师对象添加角色名称"""
    if teacher:
        teacher.role_name = TeacherRole.get_name_by_code(teacher.role)
    return teacher

def get_teachers(skip: int, limit: int, db: Session):
    teachers = db.query(TeacherInfo).filter(TeacherInfo.is_deleted == 0).offset(skip).limit(limit).all()
    return [_add_role_name(teacher) for teacher in teachers]

def get_teachers_by_role(role: int, db: Session):
    """按教师类型获取教师列表"""
    teachers = db.query(TeacherInfo).filter(TeacherInfo.role == role, TeacherInfo.is_deleted == 0).all()
    return [_add_role_name(teacher) for teacher in teachers]

# def get_teacher_by_id(id: int, db: Session):
#     teacher = db.query(TeacherInfo).filter(TeacherInfo.id == id, TeacherInfo.is_deleted == 0).first()
#     return _add_role_name(teacher)

def get_teacher_by_teacher_id(teacher_id: str, db: Session):
    teacher = db.query(TeacherInfo).filter(TeacherInfo.teacher_id == teacher_id, TeacherInfo.is_deleted == 0).first()
    return _add_role_name(teacher)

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
    return _add_role_name(db_teacher)

def update_teacher(teacher_id: str, teacher: TeacherUpdate, db: Session):
    db_teacher = get_teacher_by_teacher_id(teacher_id, db)
    if db_teacher:
        update_data = teacher.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_teacher, key, value)
        db.commit()
        db.refresh(db_teacher)
        db_teacher = _add_role_name(db_teacher)
    return db_teacher

def delete_teacher(teacher_id: str, db: Session):
    db_teacher = get_teacher_by_teacher_id(teacher_id, db)
    if db_teacher:
        db_teacher.is_deleted = 1
        db.commit()
    return db_teacher


# --------------- 连表查询：教师 + 代班信息 ---------------
def get_teacher_with_substitute(teacher_id: str, db: Session):
    return db.query(TeacherInfo, ClassesInfo) \
        .join(ClassesInfo, (TeacherInfo.teacher_id == ClassesInfo.teacher_id)
              & (ClassesInfo.is_deleted == 0)) \
        .filter(
        TeacherInfo.teacher_id == teacher_id,
        TeacherInfo.is_deleted == 0,  # 逻辑删除
        TeacherInfo.role.in_([1, 2]),
    ).order_by(ClassesInfo.start_date.desc()).first()
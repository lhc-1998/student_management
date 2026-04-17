from model.studentsInfo import StudentsInfo
from sqlalchemy.orm import Session
from sqlalchemy import func, case
from schema.studentSchema import StudentCreate, StudentUpdate


def get_max_student_id(db: Session):
    """获取最大学生ID"""
    max_student = db.query(StudentsInfo).order_by(StudentsInfo.student_id.desc()).first()
    return max_student.student_id if max_student else None


def get_students(db: Session, skip: int = 0, limit: int = 10):
    """获取学生列表，支持分页"""
    students = db.query(StudentsInfo).filter(StudentsInfo.is_deleted == 0).offset(skip).limit(limit).all()
    return students


def get_stu_by_stuid(db: Session, student_id: str):
    """根据学生ID查询单个学生"""
    student = db.query(StudentsInfo).filter(StudentsInfo.student_id == student_id, StudentsInfo.is_deleted == 0).first()
    return student


def create_student(db: Session, stu_id, student_in: StudentCreate):
    """创建学生"""
    # 转成字典，再手动加入 student_id
    student_dict = student_in.model_dump()
    student_dict["student_id"] = stu_id

    # 传入 ORM
    db_student = StudentsInfo(**student_dict)
    db.add(db_student)
    db.commit()
    db.refresh(db_student)
    return db_student


def update_student(db: Session, db_student: StudentsInfo, student_in: StudentUpdate) -> StudentsInfo:
    """修改学生"""
    update_data = student_in.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(db_student, field, value)
    db.commit()
    db.refresh(db_student)
    return db_student


def delete_student(db: Session, db_student: StudentsInfo) -> StudentsInfo:
    """删除学生（逻辑删除）"""
    db_student.is_deleted = 1
    db.commit()
    db.refresh(db_student)
    return db_student


def query_students(db, filters: dict = None):
    """多条件查询学生"""
    query = db.query(StudentsInfo).filter(StudentsInfo.is_deleted == 0)

    if filters:
        if filters.get('student_id'):
            query = query.filter(StudentsInfo.student_id == filters['student_id'])
        if filters.get('class_id'):
            query = query.filter(StudentsInfo.class_id == filters['class_id'])
        if filters.get('name'):
            query = query.filter(StudentsInfo.name == filters['name'])

        # 年龄区间查询
        if filters.get('min_age') is not None:
            query = query.filter(StudentsInfo.age >= filters['min_age'])
        if filters.get('max_age') is not None:
            query = query.filter(StudentsInfo.age <= filters['max_age'])

    students = query.all()
    return students


def get_gender_count(db):
    """获取性别统计数量"""
    male_count = db.query(StudentsInfo).filter(StudentsInfo.is_deleted == 0, StudentsInfo.gender == "男").count()
    female_count = db.query(StudentsInfo).filter(StudentsInfo.is_deleted == 0, StudentsInfo.gender == "女").count()
    return male_count, female_count


def get_class_stats(db: Session):
    """统计每个班级的人数以及男女生的人数"""
    query = db.query(
        StudentsInfo.class_id,
        func.count(StudentsInfo.id).label('total'),
        func.sum(
            case((StudentsInfo.gender == "男", 1), else_=0)
        ).label('male'),
        func.sum(
            case((StudentsInfo.gender == "女", 1), else_=0)
        ).label('female')
    ).filter(
        StudentsInfo.is_deleted == 0
    ).group_by(
        StudentsInfo.class_id
    )

    result = [
        {
            "class_id": row.class_id,
            "total": row.total,
            "male": row.male or 0,
            "female": row.female or 0
        }
        for row in query.all()
    ]
    return result
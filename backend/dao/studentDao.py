from model.studentsInfo import StudentsInfo
from model.teacherInfo import TeacherInfo, TeacherRole
from model.classInfo import ClassesInfo
from sqlalchemy.orm import Session
from sqlalchemy import func, case
from schema.studentSchema import StudentCreate, StudentUpdate

"""
获取学生列表，支持分页
"""


def _add_related_info(db: Session, student):
    """为学生对象添加关联信息"""
    if student:
        # 添加班级名称
        if student.class_id:
            class_info = db.query(ClassesInfo).filter(ClassesInfo.class_id == student.class_id,
                                                      ClassesInfo.is_deleted == 0).first()
            if class_info:
                student.class_name = class_info.class_name
            else:
                student.class_name = None
        # 添加顾问老师名字
        if student.advisor_id:
            teacher = db.query(TeacherInfo).filter(TeacherInfo.teacher_id == student.advisor_id,
                                                   TeacherInfo.is_deleted == 0).first()
            if teacher:
                student.advisor_name = teacher.name
            else:
                student.advisor_name = None
    return student


def get_students(db: Session, skip: int = 0, limit: int = 10):
    students = db.query(StudentsInfo).filter(StudentsInfo.is_deleted == 0).offset(skip).limit(limit).all()
    return [_add_related_info(db, student) for student in students]


# 查询单个（通过学生学号 student_id）
def get_stu_by_stuid(db: Session, student_id: str):
    student = db.query(StudentsInfo).filter(StudentsInfo.student_id == student_id, StudentsInfo.is_deleted == 0).first()
    return _add_related_info(db, student)


def validate_class_type(db: Session, class_id: str):
    """验证班级是否存在"""
    classes = db.query(ClassesInfo).filter(ClassesInfo.class_id == class_id, ClassesInfo.is_deleted == 0).first()
    if not classes:
        return False, "班级不存在"
    return True, ""


def validate_advisor_type(db: Session, advisor_id: str):
    """验证顾问教师类型是否符合要求"""
    if not advisor_id:
        return True, ""
    teacher = db.query(TeacherInfo).filter(TeacherInfo.teacher_id == advisor_id, TeacherInfo.is_deleted == 0).first()
    if not teacher:
        return False, "顾问教师不存在"
    if teacher.role != TeacherRole.CONSULTANT.code:
        return False, "教师类型必须为顾问"
    return True, ""


def create_student(db: Session, student_in: StudentCreate):
    """创建学生"""
    # 验证班级ID
    valid, message = validate_class_type(db, student_in.class_id)
    if not valid:
        raise ValueError(message)

    # 验证顾问教师类型
    if student_in.advisor_id:
        valid, message = validate_advisor_type(db, student_in.advisor_id)
        if not valid:
            raise ValueError(message)

    db_student = StudentsInfo(**student_in.model_dump())
    db.add(db_student)
    db.commit()
    db.refresh(db_student)
    return db_student


def update_student(db: Session, db_student: StudentsInfo, student_in: StudentUpdate) -> StudentsInfo:
    """修改学生"""
    update_data = student_in.model_dump(exclude_unset=True)

    # 验证老师ID是否存在
    if 'class_id' in update_data:
        valid, message = validate_class_type(db, update_data['class_id'])
        if not valid:
            raise ValueError(message)

    # 验证顾问教师类型
    if 'advisor_id' in update_data:
        valid, message = validate_advisor_type(db, update_data['advisor_id'])
        if not valid:
            raise ValueError(message)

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
    query = db.query(StudentsInfo).filter(StudentsInfo.is_deleted == 0)

    if filters:
        if filters.get('student_id'):
            query = query.filter(StudentsInfo.student_id == filters['student_id'])
        if filters.get('class_id'):
            query = query.filter(StudentsInfo.class_id == filters['class_id'])
        if filters.get('name'):
            query = query.filter(StudentsInfo.student_id == filters['name'])

        # 年龄区间查询
        if filters.get('min_age') is not None:
            query = query.filter(StudentsInfo.age >= filters['min_age'])
        if filters.get('max_age') is not None:
            query = query.filter(StudentsInfo.age <= filters['max_age'])

    students = query.all()
    # 添加关联信息
    return [_add_related_info(db, student) for student in students]


def get_gender_count(db):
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
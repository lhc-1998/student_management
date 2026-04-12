from model.classToCourseInfo import ClassCourse
from model.teacherInfo import TeacherInfo, TeacherRole
from sqlalchemy.orm import Session
from typing import List, Optional


def get_class_courses(db: Session, skip: int = 0, limit: int = 10):
    """获取班级课程关联列表"""
    return db.query(ClassCourse).filter(ClassCourse.is_deleted == 0).offset(skip).limit(limit).all()


def get_class_course_by_id(db: Session, id: int):
    """通过ID获取班级课程关联"""
    return db.query(ClassCourse).filter(ClassCourse.id == id, ClassCourse.is_deleted == 0).first()


def get_class_courses_by_class_id(db: Session, class_id: str):
    """通过班级ID获取课程关联"""
    return db.query(ClassCourse).filter(ClassCourse.class_id == class_id, ClassCourse.is_deleted == 0).all()


def get_class_courses_by_course_id(db: Session, course_id: str):
    """通过课程ID获取班级关联"""
    return db.query(ClassCourse).filter(ClassCourse.course_id == course_id, ClassCourse.is_deleted == 0).all()


def validate_teacher_type(db: Session, teacher_id: str, required_role: TeacherRole):
    """验证教师类型是否符合要求"""
    teacher = db.query(TeacherInfo).filter(TeacherInfo.teacher_id == teacher_id, TeacherInfo.is_deleted == 0).first()
    if not teacher:
        return False, "教师不存在"
    if teacher.role != required_role.code:
        return False, f"教师类型必须为{required_role.display_name}"
    return True, ""


def create_class_course(db: Session, class_id: str, course_id: str, teacher_id: str, start_time=None, end_time=None):
    """创建班级课程关联"""
    # 验证教师类型必须为授课老师
    valid, message = validate_teacher_type(db, teacher_id, TeacherRole.TEACHING_TEACHER)
    if not valid:
        raise ValueError(message)
    
    db_class_course = ClassCourse(
        class_id=class_id,
        course_id=course_id,
        teacher_id=teacher_id,
        start_time=start_time,
        end_time=end_time
    )
    db.add(db_class_course)
    db.commit()
    db.refresh(db_class_course)
    return db_class_course


def update_class_course(db: Session, id: int, class_id=None, course_id=None, teacher_id=None, start_time=None, end_time=None):
    """更新班级课程关联"""
    db_class_course = get_class_course_by_id(db, id)
    if not db_class_course:
        return None
    
    # 如果更新教师ID，验证教师类型
    if teacher_id:
        valid, message = validate_teacher_type(db, teacher_id, TeacherRole.TEACHING_TEACHER)
        if not valid:
            raise ValueError(message)
    
    update_data = {}
    if class_id is not None:
        update_data['class_id'] = class_id
    if course_id is not None:
        update_data['course_id'] = course_id
    if teacher_id is not None:
        update_data['teacher_id'] = teacher_id
    if start_time is not None:
        update_data['start_time'] = start_time
    if end_time is not None:
        update_data['end_time'] = end_time
    
    for key, value in update_data.items():
        setattr(db_class_course, key, value)
    
    db.commit()
    db.refresh(db_class_course)
    return db_class_course


def delete_class_course(db: Session, id: int):
    """删除班级课程关联"""
    db_class_course = get_class_course_by_id(db, id)
    if db_class_course:
        db_class_course.is_deleted = 1
        db.commit()
    return db_class_course

from model.classToCourseInfo import ClassCourse
from model.teacherInfo import TeacherInfo, TeacherRole
from model.courseInfo import CourseInfo
from sqlalchemy.orm import Session
from typing import List, Optional


def _add_teacher_name(class_course, db):
    """为班级课程关联对象添加教师姓名"""
    if class_course:
        teacher = db.query(TeacherInfo).filter(TeacherInfo.teacher_id == class_course.teacher_id, TeacherInfo.is_deleted == 0).first()
        if teacher:
            class_course.teacher_name = teacher.name
        else:
            class_course.teacher_name = class_course.teacher_id
    return class_course

def _add_course_name(class_course, db):
    """为班级课程关联对象添加课程名称"""
    if class_course:
        course = db.query(CourseInfo).filter(CourseInfo.course_id == class_course.course_id, CourseInfo.is_deleted == 0).first()
        if course:
            class_course.course_name = course.course_name
        else:
            class_course.course_name = class_course.course_id
    return class_course

def _add_related_info(class_course, db):
    """为班级课程关联对象添加相关信息"""
    class_course = _add_teacher_name(class_course, db)
    class_course = _add_course_name(class_course, db)
    return class_course

def get_class_courses(db: Session, skip: int = 0, limit: int = 10):
    """获取班级课程关联列表"""
    class_courses = db.query(ClassCourse).filter(ClassCourse.is_deleted == 0).offset(skip).limit(limit).all()
    return [_add_related_info(course, db) for course in class_courses]


def get_class_course_by_id(db: Session, id: int):
    """通过ID获取班级课程关联"""
    class_course = db.query(ClassCourse).filter(ClassCourse.id == id, ClassCourse.is_deleted == 0).first()
    return _add_related_info(class_course, db)


def get_class_course_by_class_and_course(db: Session, class_id: str, course_id: str):
    """通过班级ID和课程ID获取班级课程关联"""
    class_course = db.query(ClassCourse).filter(
        ClassCourse.class_id == class_id,
        ClassCourse.course_id == course_id,
        ClassCourse.is_deleted == 0
    ).first()
    return _add_related_info(class_course, db)


def get_class_courses_by_class_id(db: Session, class_id: str):
    """通过班级ID获取课程关联"""
    class_courses = db.query(ClassCourse).filter(ClassCourse.class_id == class_id, ClassCourse.is_deleted == 0).all()
    return [_add_related_info(course, db) for course in class_courses]


def get_class_courses_by_course_id(db: Session, course_id: str):
    """通过课程ID获取班级关联"""
    class_courses = db.query(ClassCourse).filter(ClassCourse.course_id == course_id, ClassCourse.is_deleted == 0).all()
    return [_add_related_info(course, db) for course in class_courses]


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


def update_class_course(db: Session, class_id: str, course_id: str, new_class_id=None, new_course_id=None, teacher_id=None, start_time=None, end_time=None):
    """更新班级课程关联"""
    db_class_course = get_class_course_by_class_and_course(db, class_id, course_id)
    if not db_class_course:
        return None
    
    # 如果更新教师ID，验证教师类型
    if teacher_id:
        valid, message = validate_teacher_type(db, teacher_id, TeacherRole.TEACHING_TEACHER)
        if not valid:
            raise ValueError(message)
    
    update_data = {}
    if new_class_id is not None:
        update_data['class_id'] = new_class_id
    if new_course_id is not None:
        update_data['course_id'] = new_course_id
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
    return _add_related_info(db_class_course, db)


def delete_class_course(db: Session, class_id: str, course_id: str):
    """删除班级课程关联"""
    db_class_course = get_class_course_by_class_and_course(db, class_id, course_id)
    if db_class_course:
        db_class_course.is_deleted = 1
        db.commit()
    return db_class_course

def batch_create_class_courses(db: Session, class_courses):
    """批量创建班级课程关联"""
    try:
        db.begin()
        created_courses = []
        for course_data in class_courses:
            # 验证教师类型必须为授课老师
            valid, message = validate_teacher_type(db, course_data['teacher_id'], TeacherRole.TEACHING_TEACHER)
            if not valid:
                raise ValueError(message)
            
            # 验证时间逻辑合理性
            if course_data.get('start_time') and course_data.get('end_time'):
                if course_data['start_time'] >= course_data['end_time']:
                    raise ValueError('开始时间必须小于结束时间')
            
            db_class_course = ClassCourse(
                class_id=course_data['class_id'],
                course_id=course_data['course_id'],
                teacher_id=course_data['teacher_id'],
                start_time=course_data.get('start_time'),
                end_time=course_data.get('end_time')
            )
            db.add(db_class_course)
            created_courses.append(db_class_course)
        db.commit()
        # 为创建的课程关联添加相关信息（教师姓名和课程名称）
        return [_add_related_info(course, db) for course in created_courses]
    except Exception as e:
        db.rollback()
        raise e

def batch_update_class_courses(db: Session, class_courses):
    """批量更新班级课程关联"""
    try:
        db.begin()
        updated_courses = []
        for course_data in class_courses:
            # 使用 class_id 和 course_id 作为查询条件
            db_class_course = get_class_course_by_class_and_course(db, course_data['class_id'], course_data['course_id'])
            if not db_class_course:
                raise ValueError(f"班级课程关联 {course_data['class_id']}-{course_data['course_id']} 不存在")
            
            # 如果更新教师ID，验证教师类型
            if 'teacher_id' in course_data:
                valid, message = validate_teacher_type(db, course_data['teacher_id'], TeacherRole.TEACHING_TEACHER)
                if not valid:
                    raise ValueError(message)
            
            # 验证时间逻辑合理性
            start_time = course_data.get('start_time', db_class_course.start_time)
            end_time = course_data.get('end_time', db_class_course.end_time)
            if start_time and end_time:
                if start_time >= end_time:
                    raise ValueError('开始时间必须小于结束时间')
            
            # 更新字段
            update_data = {}
            if 'new_class_id' in course_data:
                update_data['class_id'] = course_data['new_class_id']
            if 'new_course_id' in course_data:
                update_data['course_id'] = course_data['new_course_id']
            if 'teacher_id' in course_data:
                update_data['teacher_id'] = course_data['teacher_id']
            if 'start_time' in course_data:
                update_data['start_time'] = course_data['start_time']
            if 'end_time' in course_data:
                update_data['end_time'] = course_data['end_time']
            
            for key, value in update_data.items():
                setattr(db_class_course, key, value)
            
            updated_courses.append(db_class_course)
        db.commit()
        # 为更新的课程关联添加相关信息（教师姓名和课程名称）
        return [_add_related_info(course, db) for course in updated_courses]
    except Exception as e:
        db.rollback()
        raise e

def batch_delete_class_courses(db: Session, class_course_pairs):
    """批量删除班级课程关联"""
    try:
        db.begin()
        deleted_courses = []
        for pair in class_course_pairs:
            class_id = pair['class_id']
            course_id = pair['course_id']
            db_class_course = get_class_course_by_class_and_course(db, class_id, course_id)
            if db_class_course:
                db_class_course.is_deleted = 1
                deleted_courses.append(db_class_course)
        db.commit()
        return deleted_courses
    except Exception as e:
        db.rollback()
        raise e

def get_class_courses_by_filters(db: Session, filters):
    """按条件筛选班级课程关联"""
    query = db.query(ClassCourse).filter(ClassCourse.is_deleted == 0)
    
    if filters.get('class_id'):
        query = query.filter(ClassCourse.class_id == filters['class_id'])
    if filters.get('course_id'):
        query = query.filter(ClassCourse.course_id == filters['course_id'])
    if filters.get('teacher_id'):
        query = query.filter(ClassCourse.teacher_id == filters['teacher_id'])
    if filters.get('start_time'):
        query = query.filter(ClassCourse.start_time >= filters['start_time'])
    if filters.get('end_time'):
        query = query.filter(ClassCourse.end_time <= filters['end_time'])
    
    class_courses = query.all()
    return [_add_related_info(course, db) for course in class_courses]

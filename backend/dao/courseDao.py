from model.courseInfo import CourseInfo
from sqlalchemy.orm import Session
from schema.courseSchema import CourseCreate, CourseUpdate

def get_courses(skip: int, limit: int, db: Session):
    return db.query(CourseInfo).filter(CourseInfo.is_deleted == 0).offset(skip).limit(limit).all()

# def get_course_by_id(course_id: str, db: Session):
#     return db.query(CourseInfo).filter(CourseInfo.course_id == course_id, CourseInfo.is_deleted == 0).first()

def get_course_by_course_id(course_id: str, db: Session):
    return db.query(CourseInfo).filter(CourseInfo.course_id == course_id, CourseInfo.is_deleted == 0).first()

def create_course(course: CourseCreate, db: Session):
    db_course = CourseInfo(
        course_id=course.course_id,
        course_name=course.course_name
    )
    db.add(db_course)
    db.commit()
    db.refresh(db_course)
    return db_course

def update_course(course_id: str, course: CourseUpdate, db: Session):
    db_course = get_course_by_course_id(course_id, db)
    if db_course:
        update_data = course.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_course, key, value)
        db.commit()
        db.refresh(db_course)
    return db_course

def delete_course(course_id: str, db: Session):
    db_course = get_course_by_course_id(course_id, db)
    if db_course:
        db_course.is_deleted = 1
        db.commit()
    return db_course

from sqlalchemy.orm import Session
from model.studentsInfo import StudentsInfo
from schema.studentSchema import StudentCreate, StudentUpdata
from datetime import datetime


#1、查询
def get_student(db: Session,skip: int,limit: int):
    return db.query(StudentsInfo).offset(skip).limit(limit).all()

#2、通过学生id或者学生
def get_student_by_id(db: Session,
                      student_id: str):
    return db.query(StudentsInfo).filter(StudentsInfo.student_id == student_id).first()
#2.1按学生id、公司名称、薪资范围进行综合查询
# def get_students(db: Session,
#                  student_id:
#                  ):
#     return db.query(Student).filter(Student.student_id == student_id).first()

#3、创建学生数据
def add_student(db: Session,student: StudentCreate):
    # 检查学生ID是否已存在
    existing_student = get_student_by_id(db, student.student_id)
    if existing_student:
        return None
    # 创建学生对象
    new_student = StudentsInfo(
        student_id=student.student_id,
        class_id=student.class_id,
        name=student.name,
        native_place=student.native_place,
        graduate_school=student.graduate_school,
        major=student.major,
        enrollment_date=student.enrollment_date,
        graduation_date=student.graduation_date,
        education_level=student.education_level,
        age=student.age,
        gender=student.gender,
        is_deleted=False,
        create_time=datetime.now(),
        update_time=datetime.now()
    )
    # 保存到数据库
    db.add(new_student)
    db.commit()
    db.refresh(new_student)
    return new_student

#4、删除学生(逻辑删除）
def delete_student(db: Session, student_id: str):
    student = get_student_by_id(db, student_id)
    if not student:
        return None
    if student.is_deleted == True:
        return None
    student.is_deleted = True
    student.update_time = datetime.now()
    db.commit()
    db.refresh(student)
    return {"code": 200, "message": f"学生{student_id}已删除"}

#更新学生
def update_student(db: Session, student_id:str,student: StudentUpdata):
    stu= get_student_by_id(db, student_id)
    if stu:
        stu.name = student.name
        stu.class_id = student.class_id
        stu.native_place = student.native_place
        stu.graduate_school = student.graduate_school
        stu.major = student.major
        stu.enrollment_date = student.enrollment_date
        stu.graduation_date = student.graduation_date
        stu.age = student.age
        stu.gender = student.gender
        stu.education_level = student.education_level
        stu.update_time = datetime.now()
        db.commit()
        db.refresh(stu)
        return stu





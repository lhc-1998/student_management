from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from db.database import get_db
from dao import studentDao
from schema.studentSchema import StudentCreate, StudentUpdate, StudentResponse

stu_router = APIRouter()

"""
查询学生列表
"""
@stu_router.get("/", response_model=List[StudentResponse] ,description="查询学生列表")
async def read_students(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    students = studentDao.get_students(db, skip=skip, limit=limit)
    return students

"""
查询指定 学生ID 的学生信息
"""
@stu_router.get("/{student_id}", response_model=StudentResponse)
async def read_student(student_id: str, db: Session = Depends(get_db)):
    db_student = studentDao.get_stu_by_stuid(db, student_id)
    if db_student is None:
        raise HTTPException(status_code=404, detail="查找失败")
    return db_student

"""
创建学生
"""
@stu_router.post("/", response_model=StudentResponse)
async def create_student(student: StudentCreate, db: Session = Depends(get_db)):
    # 检查学号是否已存在
    db_student = studentDao.get_stu_by_stuid(db, student_id=student.student_id)
    if db_student:
        raise HTTPException(status_code=400, detail="Student ID already registered")
    return studentDao.create_student(db=db, student_in=student)

"""
更新学生信息
"""
@stu_router.put("/{student_id}", response_model=StudentResponse, description="更新学生信息")
async def update_student(student_id: str, student: StudentUpdate, db: Session = Depends(get_db)):
    db_student = studentDao.get_stu_by_stuid(db, student_id)
    if db_student is None:
        raise HTTPException(status_code=404, detail="Student not found")
    return studentDao.update_student(db=db, db_student=db_student, student_in=student)

"""
删除学生信息
"""
@stu_router.delete("/{student_id}", response_model=StudentResponse)
async def delete_student(student_id: str, db: Session = Depends(get_db)):
    """删除学生信息（逻辑删除）"""
    db_student = studentDao.get_stu_by_stuid(db, student_id)
    if db_student is None:
        raise HTTPException(status_code=404, detail="Student not found")
    return studentDao.delete_student(db=db, db_student=db_student)



from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from db.database import get_db
from dao import studentDao
from schema.studentSchema import StudentCreate, StudentUpdate, StudentResponse, StudentQuery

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
@stu_router.get("/{student_id}", response_model=StudentResponse, description="查询指定 学生ID 的学生信息")
async def read_student(student_id: str, db: Session = Depends(get_db)):
    db_student = studentDao.get_stu_by_stuid(db, student_id)
    if db_student is None:
        raise HTTPException(status_code=404, detail="查找失败")
    return db_student

"""
创建学生
"""
@stu_router.post("/", response_model=StudentResponse, description="创建学生")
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
@stu_router.delete("/{student_id}", response_model=StudentResponse, description="删除学生信息")
async def delete_student(student_id: str, db: Session = Depends(get_db)):
    """删除学生信息（逻辑删除）"""
    db_student = studentDao.get_stu_by_stuid(db, student_id)
    if db_student is None:
        raise HTTPException(status_code=404, detail="Student not found")
    return studentDao.delete_student(db=db, db_student=db_student)

"""
多条件查询
"""
@stu_router.post("/query", response_model=List[StudentResponse], description="多条件查询")
async def query_students(query: StudentQuery, db: Session = Depends(get_db)):
    # 将 Pydantic 模型转为字典，过滤掉 None 值
    filters = query.model_dump(exclude_none=True)
    # 如果过滤完没有任何条件，可以选择报错或者给个默认限制
    if not filters:
        raise HTTPException(status_code=400, detail="请至少提供一个查询条件")

    students = studentDao.query_students(db, filters)
    return students




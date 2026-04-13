from db.database import get_db
from fastapi import APIRouter, Depends
from dao import courseDao
from schema.courseSchema import CourseCreate, CourseUpdate, CourseResponse
from schema.base_response import BaseResponse
from sqlalchemy.orm import Session
from typing import List

course_router = APIRouter(prefix="/courses", tags=["课程管理"])

@course_router.get("/", response_model=BaseResponse[List[CourseResponse]])
async def get_courses(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    try:
        ls = courseDao.get_courses(skip, limit, db)
        return BaseResponse.success(data=ls)
    except Exception as e:
        return BaseResponse.error(message=str(e))

@course_router.get("/{course_id}", response_model=BaseResponse[CourseResponse])
async def get_course(course_id: str, db: Session = Depends(get_db)):
    try:
        course = courseDao.get_course_by_course_id(course_id, db)
        if course:
            return BaseResponse.success(data=course)
        return BaseResponse.error(code=404, message="课程不存在")
    except Exception as e:
        return BaseResponse.error(message=str(e))

@course_router.post("/", response_model=BaseResponse[CourseResponse])
async def create_course(course: CourseCreate, db: Session = Depends(get_db)):
    try:
        # 检查课程ID是否已存在
        exist = courseDao.get_course_by_course_id(course.course_id, db)
        if exist:
            return BaseResponse.error(message="该课程ID已存在")
        new_course = courseDao.create_course(course, db)
        return BaseResponse.success(message="创建成功", data=new_course)
    except Exception as e:
        return BaseResponse.error(message=str(e))

@course_router.put("/{course_id}", response_model=BaseResponse[CourseResponse])
async def update_course(course_id: str, course: CourseUpdate, db: Session = Depends(get_db)):
    try:
        updated_course = courseDao.update_course(course_id, course, db)
        if updated_course:
            return BaseResponse.success(message="更新成功", data=updated_course)
        return BaseResponse.error(code=404, message="课程不存在")
    except Exception as e:
        return BaseResponse.error(message=str(e))

@course_router.delete("/{course_id}", response_model=BaseResponse)
async def delete_course(course_id: str, db: Session = Depends(get_db)):
    try:
        result = courseDao.delete_course(course_id, db)
        if result:
            return BaseResponse.success(message="删除成功")
        return BaseResponse.error(code=404, message="课程不存在")
    except Exception as e:
        return BaseResponse.error(message=str(e))

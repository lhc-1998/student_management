from db.database import get_db
from fastapi import APIRouter, Depends
from dao import classCourseDao
from schema.base_response import BaseResponse
from sqlalchemy.orm import Session
from typing import List

class_course_router = APIRouter(prefix="/class-courses", tags=["班级课程管理"])

@class_course_router.get("/", response_model=BaseResponse[List], description="获取班级课程关联列表")
async def get_class_courses(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    try:
        class_courses = classCourseDao.get_class_courses(db, skip, limit)
        return BaseResponse.success(data=class_courses)
    except Exception as e:
        return BaseResponse.error(message=str(e))

@class_course_router.get("/{id}", response_model=BaseResponse, description="获取班级课程关联详情")
async def get_class_course(id: int, db: Session = Depends(get_db)):
    try:
        class_course = classCourseDao.get_class_course_by_id(db, id)
        if class_course:
            return BaseResponse.success(data=class_course)
        return BaseResponse.error(code=404, message="班级课程关联不存在")
    except Exception as e:
        return BaseResponse.error(message=str(e))

@class_course_router.get("/class/{class_id}", response_model=BaseResponse[List], description="通过班级ID获取课程关联")
async def get_class_courses_by_class(class_id: str, db: Session = Depends(get_db)):
    try:
        class_courses = classCourseDao.get_class_courses_by_class_id(db, class_id)
        return BaseResponse.success(data=class_courses)
    except Exception as e:
        return BaseResponse.error(message=str(e))

@class_course_router.get("/course/{course_id}", response_model=BaseResponse[List], description="通过课程ID获取班级关联")
async def get_class_courses_by_course(course_id: str, db: Session = Depends(get_db)):
    try:
        class_courses = classCourseDao.get_class_courses_by_course_id(db, course_id)
        return BaseResponse.success(data=class_courses)
    except Exception as e:
        return BaseResponse.error(message=str(e))

@class_course_router.post("/", response_model=BaseResponse, description="创建班级课程关联")
async def create_class_course(class_id: str, course_id: str, teacher_id: str, start_time=None, end_time=None, db: Session = Depends(get_db)):
    try:
        new_class_course = classCourseDao.create_class_course(db, class_id, course_id, teacher_id, start_time, end_time)
        return BaseResponse.success(message="创建成功", data=new_class_course)
    except ValueError as e:
        return BaseResponse.error(code=400, message=str(e))
    except Exception as e:
        return BaseResponse.error(message=str(e))

@class_course_router.put("/{id}", response_model=BaseResponse, description="更新班级课程关联")
async def update_class_course(id: int, class_id=None, course_id=None, teacher_id=None, start_time=None, end_time=None, db: Session = Depends(get_db)):
    try:
        updated_class_course = classCourseDao.update_class_course(db, id, class_id, course_id, teacher_id, start_time, end_time)
        if updated_class_course:
            return BaseResponse.success(message="更新成功", data=updated_class_course)
        return BaseResponse.error(code=404, message="班级课程关联不存在")
    except ValueError as e:
        return BaseResponse.error(code=400, message=str(e))
    except Exception as e:
        return BaseResponse.error(message=str(e))

@class_course_router.delete("/{id}", response_model=BaseResponse, description="删除班级课程关联")
async def delete_class_course(id: int, db: Session = Depends(get_db)):
    try:
        result = classCourseDao.delete_class_course(db, id)
        if result:
            return BaseResponse.success(message="删除成功")
        return BaseResponse.error(code=404, message="班级课程关联不存在")
    except Exception as e:
        return BaseResponse.error(message=str(e))

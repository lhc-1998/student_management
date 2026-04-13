from db.database import get_db
from fastapi import APIRouter, Depends
from dao import classCourseDao
from schema.base_response import BaseResponse
from schema.classCourseSchema import ClassCourseResponse
from sqlalchemy.orm import Session
from typing import List

class_course_router = APIRouter(prefix="/class-courses", tags=["班级课程管理"])

@class_course_router.get("/", response_model=BaseResponse[List[ClassCourseResponse]], description="获取班级课程关联列表")
async def get_class_courses(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    try:
        class_courses = classCourseDao.get_class_courses(db, skip, limit)
        return BaseResponse.success(data=class_courses)
    except Exception as e:
        return BaseResponse.error(message=str(e))

@class_course_router.get("/class/{class_id}/", response_model=BaseResponse[List[ClassCourseResponse]], description="通过班级ID获取课程关联")
async def get_class_courses_by_class(class_id: str, db: Session = Depends(get_db)):
    try:
        class_courses = classCourseDao.get_class_courses_by_class_id(db, class_id)
        return BaseResponse.success(data=class_courses)
    except Exception as e:
        return BaseResponse.error(message=str(e))

@class_course_router.get("/course/{course_id}/", response_model=BaseResponse[List[ClassCourseResponse]], description="通过课程ID获取班级关联")
async def get_class_courses_by_course(course_id: str, db: Session = Depends(get_db)):
    try:
        class_courses = classCourseDao.get_class_courses_by_course_id(db, course_id)
        return BaseResponse.success(data=class_courses)
    except Exception as e:
        return BaseResponse.error(message=str(e))

@class_course_router.get("/{class_id}/{course_id}/", response_model=BaseResponse[ClassCourseResponse], description="获取班级课程关联详情")
async def get_class_course(class_id: str, course_id: str, db: Session = Depends(get_db)):
    try:
        class_course = classCourseDao.get_class_course_by_class_and_course(db, class_id, course_id)
        if class_course:
            return BaseResponse.success(data=class_course)
        return BaseResponse.error(code=404, message="班级课程关联不存在")
    except Exception as e:
        return BaseResponse.error(message=str(e))

@class_course_router.post("/", response_model=BaseResponse[ClassCourseResponse], description="创建班级课程关联")
async def create_class_course(data: dict, db: Session = Depends(get_db)):
    try:
        class_id = data.get('class_id')
        course_id = data.get('course_id')
        teacher_id = data.get('teacher_id')
        start_time = data.get('start_time')
        end_time = data.get('end_time')
        
        if not class_id or not course_id or not teacher_id:
            return BaseResponse.error(code=400, message="班级ID、课程ID和教师ID不能为空")
            
        new_class_course = classCourseDao.create_class_course(db, class_id, course_id, teacher_id, start_time, end_time)
        return BaseResponse.success(message="创建成功", data=new_class_course)
    except ValueError as e:
        return BaseResponse.error(code=400, message=str(e))
    except Exception as e:
        return BaseResponse.error(message=str(e))

@class_course_router.put("/{class_id}/{course_id}/", response_model=BaseResponse[ClassCourseResponse], description="更新班级课程关联")
async def update_class_course(class_id: str, course_id: str, data: dict, db: Session = Depends(get_db)):
    try:
        teacher_id = data.get('teacher_id')
        start_time = data.get('start_time')
        end_time = data.get('end_time')
        
        if not teacher_id:
            return BaseResponse.error(code=400, message="教师ID不能为空")
            
        # 首先通过class_id和course_id获取班级课程关联
        class_course = classCourseDao.get_class_course_by_class_and_course(db, class_id, course_id)
        if not class_course:
            return BaseResponse.error(code=404, message="班级课程关联不存在")
        
        # 然后使用id更新
        updated_class_course = classCourseDao.update_class_course(db, class_course.id, class_id, course_id, teacher_id, start_time, end_time)
        if updated_class_course:
            return BaseResponse.success(message="更新成功", data=updated_class_course)
        return BaseResponse.error(code=404, message="班级课程关联不存在")
    except ValueError as e:
        return BaseResponse.error(code=400, message=str(e))
    except Exception as e:
        return BaseResponse.error(message=str(e))

@class_course_router.delete("/{class_id}/{course_id}/", response_model=BaseResponse, description="删除班级课程关联")
async def delete_class_course(class_id: str, course_id: str, db: Session = Depends(get_db)):
    try:
        # 首先通过class_id和course_id获取班级课程关联
        class_course = classCourseDao.get_class_course_by_class_and_course(db, class_id, course_id)
        if not class_course:
            return BaseResponse.error(code=404, message="班级课程关联不存在")
        
        # 然后使用id删除
        result = classCourseDao.delete_class_course(db, class_course.id)
        if result:
            return BaseResponse.success(message="删除成功")
        return BaseResponse.error(code=404, message="班级课程关联不存在")
    except Exception as e:
        return BaseResponse.error(message=str(e))

@class_course_router.post("/batch/create/", response_model=BaseResponse[List[ClassCourseResponse]], description="批量创建班级课程关联")
async def batch_create_class_courses(class_courses: List[dict], db: Session = Depends(get_db)):
    try:
        created_courses = classCourseDao.batch_create_class_courses(db, class_courses)
        return BaseResponse.success(message="批量创建成功", data=created_courses)
    except ValueError as e:
        return BaseResponse.error(code=400, message=str(e))
    except Exception as e:
        return BaseResponse.error(message=str(e))

@class_course_router.put("/batch/update/", response_model=BaseResponse[List[ClassCourseResponse]], description="批量更新班级课程关联")
async def batch_update_class_courses(class_courses: List[dict], db: Session = Depends(get_db)):
    try:
        updated_courses = classCourseDao.batch_update_class_courses(db, class_courses)
        return BaseResponse.success(message="批量更新成功", data=updated_courses)
    except ValueError as e:
        return BaseResponse.error(code=400, message=str(e))
    except Exception as e:
        return BaseResponse.error(message=str(e))

@class_course_router.delete("/batch/delete/", response_model=BaseResponse, description="批量删除班级课程关联")
async def batch_delete_class_courses(class_course_pairs: List[dict], db: Session = Depends(get_db)):
    try:
        deleted_courses = classCourseDao.batch_delete_class_courses(db, class_course_pairs)
        return BaseResponse.success(message=f"批量删除成功，共删除 {len(deleted_courses)} 条记录")
    except Exception as e:
        return BaseResponse.error(message=str(e))

@class_course_router.post("/filter/", response_model=BaseResponse[List[ClassCourseResponse]], description="按条件筛选班级课程关联")
async def filter_class_courses(filters: dict, db: Session = Depends(get_db)):
    try:
        class_courses = classCourseDao.get_class_courses_by_filters(db, filters)
        return BaseResponse.success(data=class_courses)
    except Exception as e:
        return BaseResponse.error(message=str(e))

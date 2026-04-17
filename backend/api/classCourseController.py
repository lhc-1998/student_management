from db.database import get_db
from fastapi import APIRouter, Depends
from schema.base_response import BaseResponse
from schema.classCourseSchema import ClassCourseResponse, ClassCourseCreate, ClassCourseUpdate, ClassCourseFilter
from sqlalchemy.orm import Session
from typing import List
from service.classCourseService import ClassCourseService
from core import get_api_logger

class_course_router = APIRouter(prefix="/class-courses", tags=["班级课程管理"])
logger = get_api_logger()

@class_course_router.get("/", response_model=BaseResponse[List[ClassCourseResponse]], description="获取班级课程关联列表")
async def get_class_courses(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    logger.info(f"获取班级课程关联列表，skip={skip}, limit={limit}")
    try:
        class_courses = ClassCourseService.get_class_courses_list(db, skip, limit)
        return BaseResponse.success(data=class_courses)
    except Exception as e:
        logger.error(f"获取班级课程关联列表失败: {str(e)}")
        return BaseResponse.error(message=str(e))

@class_course_router.get("/class/{class_id}/", response_model=BaseResponse[List[ClassCourseResponse]], description="通过班级ID获取课程关联")
async def get_class_courses_by_class(class_id: str, db: Session = Depends(get_db)):
    logger.info(f"获取班级 {class_id} 的所有课程关联")
    try:
        class_courses = ClassCourseService.get_class_courses_by_class(db, class_id)
        return BaseResponse.success(data=class_courses)
    except Exception as e:
        logger.error(f"获取班级课程关联失败: {str(e)}")
        return BaseResponse.error(message=str(e))

@class_course_router.get("/course/{course_id}/", response_model=BaseResponse[List[ClassCourseResponse]], description="通过课程ID获取班级关联")
async def get_class_courses_by_course(course_id: str, db: Session = Depends(get_db)):
    logger.info(f"获取课程 {course_id} 的所有班级关联")
    try:
        class_courses = ClassCourseService.get_class_courses_by_course(db, course_id)
        return BaseResponse.success(data=class_courses)
    except Exception as e:
        logger.error(f"获取课程班级关联失败: {str(e)}")
        return BaseResponse.error(message=str(e))

@class_course_router.get("/{class_id}/{course_id}/", response_model=BaseResponse[ClassCourseResponse], description="获取班级课程关联详情")
async def get_class_course(class_id: str, course_id: str, db: Session = Depends(get_db)):
    logger.info(f"获取班级课程关联详情，班级ID={class_id}, 课程ID={course_id}")
    try:
        class_course = ClassCourseService.get_class_course_by_class_and_course(db, class_id, course_id)
        if class_course:
            return BaseResponse.success(data=class_course)
        return BaseResponse.error(code=404, message="班级课程关联不存在")
    except Exception as e:
        logger.error(f"获取班级课程关联详情失败: {str(e)}")
        return BaseResponse.error(message=str(e))

@class_course_router.post("/", response_model=BaseResponse[ClassCourseResponse], description="创建班级课程关联")
async def create_class_course(data: ClassCourseCreate, db: Session = Depends(get_db)):
    logger.info(f"创建班级课程关联，班级ID={data.class_id}, 课程ID={data.course_id}")
    try:
        new_class_course = ClassCourseService.create_class_course(db, data)
        return BaseResponse.success(message="创建成功", data=new_class_course)
    except ValueError as e:
        logger.warning(f"创建班级课程关联失败: {str(e)}")
        return BaseResponse.error(code=400, message=str(e))
    except Exception as e:
        logger.error(f"创建班级课程关联失败: {str(e)}")
        return BaseResponse.error(message=str(e))

@class_course_router.put("/{class_id}/{course_id}/", response_model=BaseResponse[ClassCourseResponse], description="更新班级课程关联")
async def update_class_course(class_id: str, course_id: str, data: ClassCourseUpdate, db: Session = Depends(get_db)):
    logger.info(f"更新班级课程关联，班级ID={class_id}, 课程ID={course_id}")
    try:
        updated_class_course = ClassCourseService.update_class_course(db, class_id, course_id, data)
        if updated_class_course:
            return BaseResponse.success(message="更新成功", data=updated_class_course)
        return BaseResponse.error(code=404, message="班级课程关联不存在")
    except ValueError as e:
        logger.warning(f"更新班级课程关联失败: {str(e)}")
        return BaseResponse.error(code=400, message=str(e))
    except Exception as e:
        logger.error(f"更新班级课程关联失败: {str(e)}")
        return BaseResponse.error(message=str(e))

@class_course_router.delete("/{class_id}/{course_id}/", response_model=BaseResponse, description="删除班级课程关联")
async def delete_class_course(class_id: str, course_id: str, db: Session = Depends(get_db)):
    logger.info(f"删除班级课程关联，班级ID={class_id}, 课程ID={course_id}")
    try:
        result = ClassCourseService.delete_class_course(db, class_id, course_id)
        if result:
            return BaseResponse.success(message="删除成功")
        return BaseResponse.error(code=404, message="班级课程关联不存在")
    except ValueError as e:
        logger.warning(f"删除班级课程关联失败: {str(e)}")
        return BaseResponse.error(code=400, message=str(e))
    except Exception as e:
        logger.error(f"删除班级课程关联失败: {str(e)}")
        return BaseResponse.error(message=str(e))

@class_course_router.post("/batch/create/", response_model=BaseResponse[List[ClassCourseResponse]], description="批量创建班级课程关联")
async def batch_create_class_courses(class_courses: List[ClassCourseCreate], db: Session = Depends(get_db)):
    logger.info(f"批量创建班级课程关联，数量={len(class_courses)}")
    try:
        # 将Pydantic模型列表转换为字典列表
        class_courses_dict = [course.model_dump() for course in class_courses]
        created_courses = ClassCourseService.batch_create_class_courses(db, class_courses_dict)
        return BaseResponse.success(message="批量创建成功", data=created_courses)
    except ValueError as e:
        logger.warning(f"批量创建班级课程关联失败: {str(e)}")
        return BaseResponse.error(code=400, message=str(e))
    except Exception as e:
        logger.error(f"批量创建班级课程关联失败: {str(e)}")
        return BaseResponse.error(message=str(e))

@class_course_router.put("/batch/update/", response_model=BaseResponse[List[ClassCourseResponse]], description="批量更新班级课程关联")
async def batch_update_class_courses(class_courses: List[ClassCourseUpdate], db: Session = Depends(get_db)):
    logger.info(f"批量更新班级课程关联，数量={len(class_courses)}")
    try:
        # 将Pydantic模型列表转换为字典列表
        class_courses_dict = [course.model_dump() for course in class_courses]
        updated_courses = ClassCourseService.batch_update_class_courses(db, class_courses_dict)
        return BaseResponse.success(message="批量更新成功", data=updated_courses)
    except ValueError as e:
        logger.warning(f"批量更新班级课程关联失败: {str(e)}")
        return BaseResponse.error(code=400, message=str(e))
    except Exception as e:
        logger.error(f"批量更新班级课程关联失败: {str(e)}")
        return BaseResponse.error(message=str(e))

@class_course_router.delete("/batch/delete/", response_model=BaseResponse, description="批量删除班级课程关联")
async def batch_delete_class_courses(class_course_pairs: List[dict], db: Session = Depends(get_db)):
    logger.info(f"批量删除班级课程关联，数量={len(class_course_pairs)}")
    try:
        deleted_courses = ClassCourseService.batch_delete_class_courses(db, class_course_pairs)
        return BaseResponse.success(message=f"批量删除成功，共删除 {len(deleted_courses)} 条记录")
    except Exception as e:
        logger.error(f"批量删除班级课程关联失败: {str(e)}")
        return BaseResponse.error(message=str(e))

@class_course_router.post("/filter/", response_model=BaseResponse[List[ClassCourseResponse]], description="按条件筛选班级课程关联")
async def filter_class_courses(filters: ClassCourseFilter, db: Session = Depends(get_db)):
    logger.info(f"按条件筛选班级课程关联")
    try:
        class_courses = ClassCourseService.filter_class_courses(db, filters)
        return BaseResponse.success(data=class_courses)
    except Exception as e:
        logger.error(f"筛选班级课程关联失败: {str(e)}")
        return BaseResponse.error(message=str(e))

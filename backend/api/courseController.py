from db.database import get_db
from fastapi import APIRouter, Depends
from service import courseService
from schema.courseSchema import CourseCreate, CourseUpdate, CourseResponse
from schema.base_response import BaseResponse
from sqlalchemy.orm import Session
from typing import List
from core import get_api_logger

logger = get_api_logger()

course_router = APIRouter(prefix="/courses", tags=["课程管理"])

@course_router.get("/", response_model=BaseResponse[List[CourseResponse]], description="获取课程列表")
async def get_courses(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    logger.info(f"查询课程列表，skip={skip}, limit={limit}")
    try:
        ls = courseService.CourseService.get_courses_list(db, skip=skip, limit=limit)
        logger.info(f"成功查询到 {len(ls)} 条课程记录")
        return BaseResponse.success(data=ls)
    except Exception as e:
        logger.error(f"查询课程列表失败: {str(e)}")
        return BaseResponse.error(message=str(e))

@course_router.get("/{course_id}", response_model=BaseResponse[CourseResponse], description="获取课程详情")
async def get_course(course_id: str, db: Session = Depends(get_db)):
    logger.info(f"查询课程详情，课程ID={course_id}")
    try:
        course = courseService.CourseService.get_course_by_id(db, course_id)
        if course:
            logger.info(f"成功查询课程: {course_id}")
            return BaseResponse.success(data=course)
        logger.warning(f"课程不存在: {course_id}")
        return BaseResponse.error(code=404, message="课程不存在")
    except Exception as e:
        logger.error(f"查询课程详情失败: {str(e)}")
        return BaseResponse.error(message=str(e))

@course_router.post("/", response_model=BaseResponse[CourseResponse], description="创建课程")
async def create_course(course: CourseCreate, db: Session = Depends(get_db)):
    logger.info(f"创建课程，课程ID={course.course_id}, 课程名称={course.course_name}")
    try:
        new_course = courseService.CourseService.create_course(db, course)
        logger.info(f"成功创建课程: {course.course_id}")
        return BaseResponse.success(message="创建成功", data=new_course)
    except ValueError as e:
        logger.warning(f"创建课程失败（参数错误）: {str(e)}")
        return BaseResponse.error(code=400, message=str(e))
    except Exception as e:
        logger.error(f"创建课程失败（系统错误）: {str(e)}")
        return BaseResponse.error(message=str(e))

@course_router.put("/{course_id}", response_model=BaseResponse[CourseResponse], description="更新课程信息")
async def update_course(course_id: str, course: CourseUpdate, db: Session = Depends(get_db)):
    logger.info(f"更新课程，课程ID={course_id}")
    try:
        updated_course = courseService.CourseService.update_course(db, course_id, course)
        logger.info(f"成功更新课程: {course_id}")
        return BaseResponse.success(message="更新成功", data=updated_course)
    except ValueError as e:
        logger.warning(f"更新课程失败（参数错误）: {str(e)}")
        return BaseResponse.error(code=400, message=str(e))
    except Exception as e:
        logger.error(f"更新课程失败（系统错误）: {str(e)}")
        return BaseResponse.error(message=str(e))

@course_router.delete("/{course_id}", response_model=BaseResponse, description="删除课程")
async def delete_course(course_id: str, db: Session = Depends(get_db)):
    logger.info(f"删除课程，课程ID={course_id}")
    try:
        courseService.CourseService.delete_course(db, course_id)
        logger.info(f"成功删除课程: {course_id}")
        return BaseResponse.success(message="删除成功")
    except ValueError as e:
        logger.warning(f"删除课程失败（参数错误）: {str(e)}")
        return BaseResponse.error(code=400, message=str(e))
    except Exception as e:
        logger.error(f"删除课程失败（系统错误）: {str(e)}")
        return BaseResponse.error(message=str(e))

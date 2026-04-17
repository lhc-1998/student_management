from db.database import get_db
from fastapi import APIRouter, Depends, Query
from service import employmentService
from schema.employmentSchema import EmploymentCreate, EmploymentUpdate, EmploymentResponse
from schema.base_response import BaseResponse
from sqlalchemy.orm import Session
from typing import List
from core import get_api_logger

logger = get_api_logger()

employment_router = APIRouter(prefix="/employments", tags=["就业管理"])

@employment_router.get("/", response_model=BaseResponse[List[EmploymentResponse]], description="获取就业列表")
async def get_employments(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    logger.info(f"查询就业列表，skip={skip}, limit={limit}")
    try:
        ls = employmentService.EmploymentService.get_employments_list(db, skip=skip, limit=limit)
        logger.info(f"成功查询到 {len(ls)} 条就业记录")
        return BaseResponse.success(data=ls)
    except Exception as e:
        logger.error(f"查询就业列表失败: {str(e)}")
        return BaseResponse.error(message=str(e))

@employment_router.get("/{id}", response_model=BaseResponse[EmploymentResponse], description="获取就业信息")
async def get_employment(id: int, db: Session = Depends(get_db)):
    logger.info(f"查询就业信息，就业ID={id}")
    try:
        employment = employmentService.EmploymentService.get_employment_by_id(db, id)
        if employment:
            logger.info(f"成功查询就业信息: {id}")
            return BaseResponse.success(data=employment)
        logger.warning(f"就业信息不存在: {id}")
        return BaseResponse.error(code=404, message="就业信息不存在")
    except Exception as e:
        logger.error(f"查询就业信息失败: {str(e)}")
        return BaseResponse.error(message=str(e))

@employment_router.post("/", response_model=BaseResponse[EmploymentResponse], description="创建就业信息")
async def create_employment(employment: EmploymentCreate, db: Session = Depends(get_db)):
    logger.info(f"创建就业信息，学生ID={employment.student_id}")
    try:
        new_employment = employmentService.EmploymentService.create_employment(db, employment)
        logger.info(f"成功创建就业信息: {new_employment.id}")
        return BaseResponse.success(message="创建成功", data=new_employment)
    except ValueError as e:
        logger.warning(f"创建就业信息失败（参数错误）: {str(e)}")
        return BaseResponse.error(code=400, message=str(e))
    except Exception as e:
        logger.error(f"创建就业信息失败（系统错误）: {str(e)}")
        return BaseResponse.error(message=str(e))

@employment_router.put("/{id}", response_model=BaseResponse[EmploymentResponse], description="更新就业信息")
async def update_employment(id: int, employment: EmploymentUpdate, db: Session = Depends(get_db)):
    logger.info(f"更新就业信息，就业ID={id}")
    try:
        updated_employment = employmentService.EmploymentService.update_employment(db, id, employment)
        logger.info(f"成功更新就业信息: {id}")
        return BaseResponse.success(message="更新成功", data=updated_employment)
    except ValueError as e:
        logger.warning(f"更新就业信息失败（参数错误）: {str(e)}")
        return BaseResponse.error(code=400, message=str(e))
    except Exception as e:
        logger.error(f"更新就业信息失败（系统错误）: {str(e)}")
        return BaseResponse.error(message=str(e))

@employment_router.delete("/{id}", response_model=BaseResponse, description="删除就业信息")
async def delete_employment(id: int, db: Session = Depends(get_db)):
    logger.info(f"删除就业信息，就业ID={id}")
    try:
        employmentService.EmploymentService.delete_employment(db, id)
        logger.info(f"成功删除就业信息: {id}")
        return BaseResponse.success(message="成功删除")
    except ValueError as e:
        logger.warning(f"删除就业信息失败（参数错误）: {str(e)}")
        return BaseResponse.error(code=400, message=str(e))
    except Exception as e:
        logger.error(f"删除就业信息失败（系统错误）: {str(e)}")
        return BaseResponse.error(message=str(e))

@employment_router.get("/stats/salary", response_model=BaseResponse, description="获取薪资排名统计")
async def get_salary_stats(db: Session = Depends(get_db), sort: str = Query("desc", description="排序方式：desc=降序(默认),asc=升序")):
    logger.info(f"获取薪资排名统计，排序方式={sort}")
    try:
        result = employmentService.EmploymentService.get_salary_stats(db, sort)
        logger.info(f"成功获取薪资排名统计，共 {len(result)} 条")
        return BaseResponse.success(data=result)
    except Exception as e:
        logger.error(f"获取薪资统计失败: {str(e)}")
        return BaseResponse.error(message=f"获取薪资统计失败：{str(e)}")

@employment_router.get("/stats/duration", response_model=BaseResponse, description="统计每个学生的就业时长")
async def get_employment_duration(db: Session = Depends(get_db)):
    logger.info("获取学生就业时长统计")
    try:
        result = employmentService.EmploymentService.get_employment_duration(db)
        logger.info(f"成功获取学生就业时长统计，共 {len(result)} 条")
        return BaseResponse.success(data=result)
    except Exception as e:
        logger.error(f"获取学生就业时长统计失败: {str(e)}")
        return BaseResponse.error(message=str(e))

@employment_router.get("/stats/class-duration", response_model=BaseResponse, description="统计每个班级的就业时长")
async def get_class_employment_duration(db: Session = Depends(get_db)):
    logger.info("获取班级就业时长统计")
    try:
        result = employmentService.EmploymentService.get_class_employment_duration(db)
        logger.info(f"成功获取班级就业时长统计，共 {len(result)} 个班级")
        return BaseResponse.success(data=result)
    except Exception as e:
        logger.error(f"获取班级就业时长统计失败: {str(e)}")
        return BaseResponse.error(message=str(e))

@employment_router.get("/avg_salary", response_model=BaseResponse, description="获取已就业学员平均薪资")
async def get_avg_salary(db: Session = Depends(get_db)):
    logger.info("获取已就业学员平均薪资")
    try:
        avg_salary = employmentService.EmploymentService.get_avg_salary(db)
        logger.info(f"成功获取平均薪资: {avg_salary}")
        return BaseResponse.success(data=avg_salary)
    except ValueError as e:
        logger.warning(f"获取平均薪资失败（参数错误）: {str(e)}")
        return BaseResponse.error(code=404, message=str(e))
    except Exception as e:
        logger.error(f"获取平均薪资失败（系统错误）: {str(e)}")
        return BaseResponse.error(message=str(e))

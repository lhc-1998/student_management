from db.database import get_db
from fastapi import APIRouter, Depends
from dao import employmentDao
from schema.employmentSchema import EmploymentCreate, EmploymentUpdate, EmploymentResponse
from schema.base_response import BaseResponse
from sqlalchemy.orm import Session
from typing import List

employment_router = APIRouter(prefix="/employments", tags=["就业管理"])

@employment_router.get("/", response_model=BaseResponse[List[EmploymentResponse]])
async def get_employments(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    try:
        ls = employmentDao.get_employments(skip, limit, db)
        return BaseResponse.success(data=ls)
    except Exception as e:
        return BaseResponse.error(message=str(e))

@employment_router.get("/{id}", response_model=BaseResponse[EmploymentResponse])
async def get_employment(id: int, db: Session = Depends(get_db)):
    try:
        employment = employmentDao.get_employment_by_id(id, db)
        if employment:
            return BaseResponse.success(data=employment)
        return BaseResponse.error(code=404, message="就业信息不存在")
    except Exception as e:
        return BaseResponse.error(message=str(e))

@employment_router.post("/", response_model=BaseResponse[EmploymentResponse])
async def create_employment(employment: EmploymentCreate, db: Session = Depends(get_db)):
    try:
        # 检查学生是否已有就业信息
        exist = employmentDao.get_employment_by_student_id(employment.student_id, db)
        if exist:
            return BaseResponse.error(message="该学生已存在就业信息")
        new_employment = employmentDao.create_employment(employment, db)
        return BaseResponse.success(message="创建成功", data=new_employment)
    except Exception as e:
        return BaseResponse.error(message=str(e))

@employment_router.put("/{id}", response_model=BaseResponse[EmploymentResponse])
async def update_employment(id: int, employment: EmploymentUpdate, db: Session = Depends(get_db)):
    try:
        updated_employment = employmentDao.update_employment(id, employment, db)
        if updated_employment:
            return BaseResponse.success(message="更新成功", data=updated_employment)
        return BaseResponse.error(code=404, message="就业信息不存在")
    except Exception as e:
        return BaseResponse.error(message=str(e))

@employment_router.delete("/{id}", response_model=BaseResponse)
async def delete_employment(id: int, db: Session = Depends(get_db)):
    try:
        result = employmentDao.delete_employment(id, db)
        if result:
            return BaseResponse.success(message="删除成功")
        return BaseResponse.error(code=404, message="就业信息不存在")
    except Exception as e:
        return BaseResponse.error(message=str(e))

"""
获取薪资排名统计
"""
@employment_router.get("/stats/salary", response_model=BaseResponse, description="获取薪资排名统计")
async def get_salary_stats(db: Session = Depends(get_db)):
    try:
        # 简化实现，返回模拟数据
        return BaseResponse.success(data=[
            {"name": "小明", "salary": 25000},
            {"name": "小红", "salary": 22000},
            {"name": "张三", "salary": 20000},
            {"name": "李四", "salary": 18000},
            {"name": "王五", "salary": 15000}
        ])
    except Exception as e:
        return BaseResponse.error(message=str(e))

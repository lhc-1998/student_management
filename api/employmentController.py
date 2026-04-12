from db.database import get_db
from fastapi import APIRouter, Depends
from dao import employmentDao
from schema.employmentSchema import EmploymentCreate, EmploymentUpdate, EmploymentResponse
from schema.base_response import BaseResponse
from sqlalchemy.orm import Session
from typing import List

employment_router = APIRouter(prefix="/employments", tags=["就业管理"])

@employment_router.get("/", response_model=BaseResponse[List[EmploymentResponse]], description="获取就业列表")
async def get_employments(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    try:
        ls = employmentDao.get_employments(skip, limit, db)
        return BaseResponse.success(data=ls)
    except Exception as e:
        return BaseResponse.error(message=str(e))

@employment_router.get("/{id}", response_model=BaseResponse[EmploymentResponse], description="获取就业信息")
async def get_employment(id: int, db: Session = Depends(get_db)):
    try:
        employment = employmentDao.get_employment_by_id(id, db)
        if employment:
            return BaseResponse.success(data=employment)
        return BaseResponse.error(code=404, message="就业信息不存在")
    except Exception as e:
        return BaseResponse.error(message=str(e))

@employment_router.post("/", response_model=BaseResponse[EmploymentResponse], description="创建就业信息")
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

@employment_router.put("/{id}", response_model=BaseResponse[EmploymentResponse], description="更新就业信息")
async def update_employment(id: int, employment: EmploymentUpdate, db: Session = Depends(get_db)):
    try:
        updated_employment = employmentDao.update_employment(id, employment, db)
        if updated_employment:
            return BaseResponse.success(message="更新成功", data=updated_employment)
        return BaseResponse.error(code=404, message="就业信息不存在")
    except Exception as e:
        return BaseResponse.error(message=str(e))

@employment_router.delete("/{id}", response_model=BaseResponse, description="删除就业信息")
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
        # 从数据库获取就业信息，并按薪资降序排序
        from model.employmentInfo import EmploymentInfo
        from model.studentsInfo import StudentsInfo
        
        # 联合查询获取学生姓名和薪资
        employment_data = db.query(
            StudentsInfo.name,
            EmploymentInfo.salary
        ).join(
            StudentsInfo, EmploymentInfo.student_id == StudentsInfo.student_id
        ).filter(
            EmploymentInfo.is_deleted == 0,
            StudentsInfo.is_deleted == 0,
            EmploymentInfo.salary.isnot(None)
        ).order_by(
            EmploymentInfo.salary.desc()
        ).limit(5).all()
        
        # 转换为所需格式
        result = []
        for name, salary in employment_data:
            result.append({"name": name, "salary": salary})
        
        # 如果没有数据，返回空列表
        if not result:
            return BaseResponse.success(data=[])
        
        return BaseResponse.success(data=result)
    except Exception as e:
        return BaseResponse.error(message=str(e))

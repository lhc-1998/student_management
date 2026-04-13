from db.database import get_db
from fastapi import APIRouter, Depends,Query
from dao import employmentDao
from schema.employmentSchema import EmploymentCreate, EmploymentUpdate, EmploymentResponse, EmploymentResponseDelete
from schema.base_response import BaseResponse
from sqlalchemy.orm import Session
from typing import List
from model.employmentInfo import EmploymentInfo
from model.studentsInfo import StudentsInfo
from model.classInfo import ClassesInfo
from datetime import datetime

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

# @employment_router.delete("/{id}", response_model=BaseResponse, description="删除就业信息")
# async def delete_employment(id: int, db: Session = Depends(get_db)):
#     try:
#         result = employmentDao.delete_employment(id, db)
#         if result:
#             return BaseResponse.success(message="删除成功")
#         return BaseResponse.error(code=404, message="就业信息不存在")
#     except Exception as e:
#         return BaseResponse.error(message=str(e))
@employment_router.delete("/{id}", response_model=EmploymentResponseDelete, description="删除就业信息")
async def delete_employment(id: int, db: Session = Depends(get_db)):
    try:
        result = employmentDao.delete_employment(id, db)
        if result:
            # return BaseResponse.success(message="删除成功")
            return EmploymentResponseDelete(code=200,message="成功删除")
        # return BaseResponse.error(code=404, message="就业信息不存在")
        return EmploymentResponseDelete(code=404,message="删除目标不存在")
    except Exception as e:
        return BaseResponse.error(message=str(e))

# """
# 获取薪资排名统计
# """
# @employment_router.get("/stats/salary", response_model=BaseResponse, description="获取薪资排名统计")
# async def get_salary_stats(db: Session = Depends(get_db)):
#     try:
#         # 联合查询获取学生姓名、班级、就业时间、就业公司和薪资
#         employment_data = db.query(
#             StudentsInfo.name,
#             ClassesInfo.class_name,
#             EmploymentInfo.offer_date,
#             EmploymentInfo.company_name,
#             EmploymentInfo.salary
#         ).join(
#             StudentsInfo, EmploymentInfo.student_id == StudentsInfo.student_id
#         ).outerjoin(
#             ClassesInfo, StudentsInfo.class_id == ClassesInfo.class_id
#         ).filter(
#             EmploymentInfo.is_deleted == 0,
#             StudentsInfo.is_deleted == 0,
#             ClassesInfo.is_deleted == 0,
#             EmploymentInfo.salary.isnot(None)
#         ).order_by(
#             EmploymentInfo.salary.desc()
#         ).limit(5).all()
#
#         # 转换为所需格式
#         result = []
#         for name, class_name, offer_date, company_name, salary in employment_data:
#             result.append({
#                 "name": name,
#                 "class_name": class_name,
#                 "employment_date": offer_date.strftime('%Y-%m-%d') if offer_date else None,
#                 "company_name": company_name,
#                 "salary": salary
#             })
#
#         # 如果没有数据，返回空列表
#         if not result:
#             return BaseResponse.success(data=[])
#
#         return BaseResponse.success(data=result)
#     except Exception as e:
#         return BaseResponse.error(message=str(e))
"""
获取薪资排名统计
"""
@employment_router.get("/stats/salary", response_model=BaseResponse, description="获取薪资排名统计")
async def get_salary_stats(db: Session = Depends(get_db),sort: str = Query("desc", description="排序方式：desc=降序(默认),asc=升序")
):
    try:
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
        )
        if sort.lower() == "asc":
            query = employment_data.order_by(EmploymentInfo.salary.asc())  # 升序（低→高）
        else:
            query = employment_data.order_by(EmploymentInfo.salary.desc())  # 降序（高→低，默认）
        #取前5条
        employment_data = query.limit(5).all()

        # 转换为所需格式
        result = [{"name": name, "salary": salary} for name, salary in employment_data]

        return BaseResponse.success(data=result)

    except Exception as e:
        return BaseResponse.error(message=f"获取薪资统计失败：{str(e)}")

"""
统计每个学生的就业时长
"""
@employment_router.get("/stats/duration", response_model=BaseResponse, description="统计每个学生的就业时长")
async def get_employment_duration(db: Session = Depends(get_db)):
    try:
        # 联合查询获取学生姓名、班级、offer下发时间
        employment_data = db.query(
            StudentsInfo.name,
            ClassesInfo.class_name,
            EmploymentInfo.offer_date
        ).join(
            StudentsInfo, EmploymentInfo.student_id == StudentsInfo.student_id
        ).outerjoin(
            ClassesInfo, StudentsInfo.class_id == ClassesInfo.class_id
        ).filter(
            EmploymentInfo.is_deleted == 0,
            StudentsInfo.is_deleted == 0,
            ClassesInfo.is_deleted == 0,
            EmploymentInfo.offer_date.isnot(None)
        ).all()
        
        # 转换为所需格式，并计算就业时长
        result = []
        current_date = datetime.now()
        for name, class_name, offer_date in employment_data:
            # 计算就业时长（天数）
            duration = (current_date - offer_date).days if offer_date else None
            
            result.append({
                "name": name,
                "class_name": class_name,
                "offer_date": offer_date.strftime('%Y-%m-%d') if offer_date else None,
                "duration_days": duration
            })
        
        # 如果没有数据，返回空列表
        if not result:
            return BaseResponse.success(data=[])
        
        return BaseResponse.success(data=result)
    except Exception as e:
        return BaseResponse.error(message=str(e))

"""
统计每个班级的就业时长
"""
@employment_router.get("/stats/class-duration", response_model=BaseResponse, description="统计每个班级的就业时长")
async def get_class_employment_duration(db: Session = Depends(get_db)):
    try:
        # 导入datetime模块
        from datetime import datetime
        
        # 首先获取所有班级
        all_classes = db.query(ClassesInfo.class_name).filter(ClassesInfo.is_deleted == 0).all()
        class_names = [cls.class_name for cls in all_classes]
        
        # 联合查询获取班级名称、offer下发时间
        employment_data = db.query(
            ClassesInfo.class_name,
            EmploymentInfo.offer_date
        ).join(
            StudentsInfo, EmploymentInfo.student_id == StudentsInfo.student_id
        ).outerjoin(
            ClassesInfo, StudentsInfo.class_id == ClassesInfo.class_id
        ).filter(
            EmploymentInfo.is_deleted == 0,
            StudentsInfo.is_deleted == 0,
            ClassesInfo.is_deleted == 0,
            EmploymentInfo.offer_date.isnot(None)
        ).all()
        
        # 按班级分组，计算每个班级的平均就业时长
        class_duration = {}
        current_date = datetime.now()
        for class_name, offer_date in employment_data:
            # 计算就业时长（天数）
            duration = (current_date - offer_date).days if offer_date else None
            if duration:
                if class_name not in class_duration:
                    class_duration[class_name] = []
                class_duration[class_name].append(duration)
        
        # 计算每个班级的平均就业时长，确保所有班级都被包含
        result = []
        for class_name in class_names:
            durations = class_duration.get(class_name, [])
            avg_duration = sum(durations) / len(durations) if durations else 0
            result.append({
                "class_name": class_name,
                "average_duration_days": round(avg_duration, 2),
                "total_students": len(durations)
            })
        
        # 如果没有数据，返回空列表
        if not result:
            return BaseResponse.success(data=[])
        
        return BaseResponse.success(data=result)
    except Exception as e:
        return BaseResponse.error(message=str(e))


@employment_router.get("/avg_salary",response_model=BaseResponse,description="获取已就业学员平均薪资")
async def get_avg_salary(db: Session = Depends(get_db)):
    try:
        avg_salary = employmentDao.get_avg_salary(db)
        if avg_salary:
            return BaseResponse.success(data=avg_salary)
        return BaseResponse.error(code=404, message="暂无就业信息")
    except Exception as e:
        return BaseResponse.error(message=str(e))
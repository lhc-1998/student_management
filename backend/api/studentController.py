from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from db.database import get_db
from dao import studentDao
from model.studentsInfo import StudentsInfo
from schema.studentSchema import StudentCreate, StudentUpdate, StudentResponse, StudentQuery
from schema.base_response import BaseResponse

stu_router = APIRouter(prefix="/students", tags=["学生模块"])

"""
查询学生列表
"""
@stu_router.get("/", response_model=BaseResponse[List[StudentResponse]], description="查询学生列表")
async def read_students(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    try:
        students = studentDao.get_students(db, skip=skip, limit=limit)
        return BaseResponse.success(data=students)
    except Exception as e:
        return BaseResponse.error(message=str(e))

"""
根据年龄区间查询学生信息
"""
@stu_router.get("/age-range", response_model=BaseResponse[List[StudentResponse]], description="根据年龄区间查询学生信息")
async def get_students_by_age_range(min_age: Optional[int] = None, max_age: Optional[int] = None, db: Session = Depends(get_db)):
    try:
        # 构建过滤条件
        filters = {}
        if min_age is not None:
            filters['min_age'] = min_age
        if max_age is not None:
            filters['max_age'] = max_age
        
        # 调用查询函数
        students = studentDao.query_students(db, filters)
        
        return BaseResponse.success(data=students)
    except Exception as e:
        return BaseResponse.error(message=str(e))

"""
查询指定 学生ID 的学生信息
"""
@stu_router.get("/{student_id}", response_model=BaseResponse[StudentResponse], description="查询指定 学生ID 的学生信息")
async def read_student(student_id: str, db: Session = Depends(get_db)):
    try:
        db_student = studentDao.get_stu_by_stuid(db, student_id)
        if db_student is None:
            return BaseResponse.error(code=404, message="查找失败")
        return BaseResponse.success(data=db_student)
    except Exception as e:
        return BaseResponse.error(message=str(e))

"""
创建学生
"""
@stu_router.post("/", response_model=BaseResponse[StudentResponse], description="创建学生")
async def create_student(student: StudentCreate, db: Session = Depends(get_db)):
    try:
        # 检查学号是否已存在
        db_student = studentDao.get_stu_by_stuid(db, student_id=student.student_id)
        if db_student:
            return BaseResponse.error(code=400, message="Student ID already registered")
        new_student = studentDao.create_student(db=db, student_in=student)
        return BaseResponse.success(message="创建成功", data=new_student)
    except ValueError as e:
        return BaseResponse.error(code=400, message=str(e))
    except Exception as e:
        return BaseResponse.error(message=str(e))

"""
更新学生信息
"""
@stu_router.put("/{student_id}", response_model=BaseResponse[StudentResponse], description="更新学生信息")
async def update_student(student_id: str, student: StudentUpdate, db: Session = Depends(get_db)):
    try:
        db_student = studentDao.get_stu_by_stuid(db, student_id)
        if db_student is None:
            return BaseResponse.error(code=404, message="Student not found")
        updated_student = studentDao.update_student(db=db, db_student=db_student, student_in=student)
        return BaseResponse.success(message="更新成功", data=updated_student)
    except ValueError as e:
        return BaseResponse.error(code=400, message=str(e))
    except Exception as e:
        return BaseResponse.error(message=str(e))

"""
删除学生信息
"""
@stu_router.delete("/{student_id}", response_model=BaseResponse[StudentResponse], description="删除学生信息")
async def delete_student(student_id: str, db: Session = Depends(get_db)):
    """删除学生信息（逻辑删除）"""
    try:
        db_student = studentDao.get_stu_by_stuid(db, student_id)
        if db_student is None:
            return BaseResponse.error(code=404, message="Student not found")
        deleted_student = studentDao.delete_student(db=db, db_student=db_student)
        return BaseResponse.success(message="删除成功", data=deleted_student)
    except Exception as e:
        return BaseResponse.error(message=str(e))

"""
多条件查询
"""
@stu_router.post("/query", response_model=BaseResponse[List[StudentResponse]], description="多条件查询")
async def query_students(query: StudentQuery, db: Session = Depends(get_db)):
    try:
        # 将 Pydantic 模型转为字典，过滤掉 None 值
        filters = query.model_dump(exclude_none=True)
        # 如果过滤完没有任何条件，可以选择报错或者给个默认限制
        if not filters:
            return BaseResponse.error(code=400, message="请至少提供一个查询条件")

        students = studentDao.query_students(db, filters)
        return BaseResponse.success(data=students)
    except Exception as e:
        return BaseResponse.error(message=str(e))

"""
获取学生性别分布统计
"""
@stu_router.get("/stats/gender", response_model=BaseResponse, description="获取学生性别分布统计")
async def get_student_gender_stats(db: Session = Depends(get_db)):
    try:
        male_count = db.query(StudentsInfo).filter(StudentsInfo.is_deleted == 0, StudentsInfo.gender == "男").count()
        female_count = db.query(StudentsInfo).filter(StudentsInfo.is_deleted == 0, StudentsInfo.gender == "女").count()
        return BaseResponse.success(data={"male": male_count, "female": female_count})
    except Exception as e:
        return BaseResponse.error(message=str(e))

"""
统计每个班级的人数以及男女生的人数
"""
@stu_router.get("/stats/class", response_model=BaseResponse, description="统计每个班级的人数以及男女生的人数")
async def get_class_stats(db: Session = Depends(get_db)):
    try:
        from sqlalchemy import func
        
        # 按班级分组，统计每个班级的总人数
        class_total = db.query(
            StudentsInfo.class_id,
            func.count(StudentsInfo.id).label('total')
        ).filter(
            StudentsInfo.is_deleted == 0
        ).group_by(
            StudentsInfo.class_id
        ).all()
        
        # 按班级和性别分组，统计每个班级的男生人数
        class_male = db.query(
            StudentsInfo.class_id,
            func.count(StudentsInfo.id).label('male')
        ).filter(
            StudentsInfo.is_deleted == 0,
            StudentsInfo.gender == "男"
        ).group_by(
            StudentsInfo.class_id
        ).all()
        
        # 按班级和性别分组，统计每个班级的女生人数
        class_female = db.query(
            StudentsInfo.class_id,
            func.count(StudentsInfo.id).label('female')
        ).filter(
            StudentsInfo.is_deleted == 0,
            StudentsInfo.gender == "女"
        ).group_by(
            StudentsInfo.class_id
        ).all()
        
        # 将结果转换为字典，方便后续处理
        total_dict = {item.class_id: item.total for item in class_total}
        male_dict = {item.class_id: item.male for item in class_male}
        female_dict = {item.class_id: item.female for item in class_female}
        
        # 构建最终结果
        result = []
        for class_id, total in total_dict.items():
            result.append({
                "class_id": class_id,
                "total": total,
                "male": male_dict.get(class_id, 0),
                "female": female_dict.get(class_id, 0)
            })
        
        return BaseResponse.success(data=result)
    except Exception as e:
        return BaseResponse.error(message=str(e))




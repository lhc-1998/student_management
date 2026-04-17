from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List, Optional
from db.database import get_db
from service.studentService import StudentService
from schema.studentSchema import StudentCreate, StudentUpdate, StudentResponse, StudentQuery, StudentUpdateResponse
from schema.base_response import BaseResponse
from core import get_api_logger

stu_router = APIRouter(prefix="/students", tags=["学生模块"])
logger = get_api_logger()

"""
查询学生列表
"""


@stu_router.get("/", response_model=BaseResponse[List[StudentResponse]], description="查询学生列表")
async def read_students(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    logger.info(f"查询学生列表，skip={skip}, limit={limit}")
    try:
        students = StudentService.get_students_list(db, skip=skip, limit=limit)
        logger.info(f"成功查询到 {len(students)} 条学生记录")
        return BaseResponse.success(data=students)
    except Exception as e:
        logger.error(f"查询学生列表失败: {str(e)}")
        return BaseResponse.error(code=500, message=str(e))


"""
根据年龄区间查询学生信息
"""


@stu_router.get("/age-range/", response_model=BaseResponse[List[StudentResponse]],
                description="根据年龄区间查询学生信息")
async def get_students_by_age_range(min_age: Optional[int] = None, max_age: Optional[int] = None,
                                    db: Session = Depends(get_db)):
    try:
        # 构建过滤条件
        filters = {}
        if min_age is not None:
            filters['min_age'] = min_age
        if max_age is not None:
            filters['max_age'] = max_age

        # 调用Service层查询函数
        students = StudentService.query_students(db, filters)

        return BaseResponse.success(data=students)
    except Exception as e:
        return BaseResponse.error(code=500, message=str(e))


"""
查询指定 学生ID 的学生信息
"""


@stu_router.get("/{student_id}/", response_model=BaseResponse[StudentResponse],
                description="查询指定 学生ID 的学生信息")
async def read_student(student_id: str, db: Session = Depends(get_db)):
    try:
        student = StudentService.get_student_by_id(db, student_id)
        if student is None:
            return BaseResponse.error(code=404, message="查找失败")
        return BaseResponse.success(data=student)
    except Exception as e:
        return BaseResponse.error(code=500, message=str(e))


"""
创建学生
"""


@stu_router.post("/", response_model=BaseResponse[StudentResponse], description="创建学生")
async def create_student(student: StudentCreate, db: Session = Depends(get_db)):
    logger.info(f"创建学生，学号={student.student_id}, 姓名={student.name}")
    try:
        new_student = StudentService.create_student(db=db, student_in=student)
        logger.info(f"成功创建学生，学号={student.student_id}")
        return BaseResponse.success(message="创建成功", data=new_student)
    except ValueError as e:
        logger.warning(f"创建学生失败（参数错误）: {str(e)}, 学号={student.student_id}")
        return BaseResponse.error(code=400, message=str(e))
    except Exception as e:
        logger.error(f"创建学生失败（系统错误）: {str(e)}, 学号={student.student_id}")
        return BaseResponse.error(code=500, message=str(e))


"""
更新学生信息
"""


@stu_router.put("/{student_id}/", response_model=BaseResponse[StudentUpdateResponse], description="更新学生信息")
async def update_student(student_id: str, student: StudentUpdate, db: Session = Depends(get_db)):
    logger.info(f"更新学生信息，学号={student_id}")
    try:
        updated_student = StudentService.update_student_info(db, student_id, student)
        logger.info(f"成功更新学生信息，学号={student_id}")
        return BaseResponse.success(message="更新成功", data=updated_student)
    except ValueError as e:
        logger.warning(f"更新学生信息失败（参数错误）: {str(e)}, 学号={student_id}")
        return BaseResponse.error(code=400, message=str(e))
    except Exception as e:
        logger.error(f"更新学生信息失败（系统错误）: {str(e)}, 学号={student_id}")
        return BaseResponse.error(code=500, message=str(e))


"""
删除学生信息
"""


@stu_router.delete("/{student_id}/", response_model=BaseResponse[StudentResponse], description="删除学生信息")
async def delete_student(student_id: str, db: Session = Depends(get_db)):
    """删除学生信息（逻辑删除）"""
    logger.info(f"删除学生，学号={student_id}")
    try:
        deleted_student = StudentService.delete_student(db, student_id)
        logger.info(f"成功删除学生，学号={student_id}")
        return BaseResponse.success(message="删除成功", data=deleted_student)
    except ValueError as e:
        logger.warning(f"删除学生失败（参数错误）: {str(e)}, 学号={student_id}")
        return BaseResponse.error(code=400, message=str(e))
    except Exception as e:
        logger.error(f"删除学生失败（系统错误）: {str(e)}, 学号={student_id}")
        return BaseResponse.error(code=500, message=str(e))


"""
多条件查询
"""


@stu_router.post("/query/", response_model=BaseResponse[List[StudentResponse]], description="多条件查询")
async def query_students(query: StudentQuery, db: Session = Depends(get_db)):
    try:
        # 将 Pydantic 模型转为字典，过滤掉 None 值
        filters = query.model_dump(exclude_none=True)
        students = StudentService.query_students(db, filters)
        return BaseResponse.success(data=students)
    except Exception as e:
        return BaseResponse.error(code=500, message=str(e))


"""
获取学生性别分布统计
"""


@stu_router.get("/stats/gender/", response_model=BaseResponse, description="获取学生性别分布统计")
async def get_student_gender_stats(db: Session = Depends(get_db)):
    try:
        male_count, female_count = StudentService.get_gender_count(db)
        return BaseResponse.success(data={"male": male_count, "female": female_count})
    except Exception as e:
        return BaseResponse.error(code=500, message=str(e))


"""
统计每个班级的人数以及男女生的人数
"""


@stu_router.get("/stats/class/", response_model=BaseResponse, description="统计每个班级的人数以及男女生的人数")
async def get_class_stats(db: Session = Depends(get_db)):
    try:
        result = StudentService.get_class_statistics(db)
        return BaseResponse.success(data=result)
    except Exception as e:
        return BaseResponse.error(code=500, message=str(e))




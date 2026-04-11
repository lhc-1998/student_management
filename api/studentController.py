"""
学生信息控制器
"""
from config.database import get_db
from fastapi import APIRouter, Depends
from dao import studentDao
from model.studentsInfo import StudentsInfo

student_router = APIRouter()


"""
查询学生列表（分页）
"""
@student_router.get("/students",description="查询学生列表（分页）")
async def get_students(skip: int = 0, limit: int = 10, db=Depends(get_db)):
    try:
        ls: list[StudentsInfo] = studentDao.get_students(skip, limit, db)

        if ls and len(ls) > 0:
            return {"message": "查询成功", "code": 200, "data": ls}
        else:
            return {"message": "无数据", "code": 404, "data": None}
    except Exception as e:
        db.rollback()
    finally:
        db.close()


"""
查询单个学生
"""
@student_router.get("/students/{student_id}",description="查询单个学生")
async def get_student(student_id: int, db=Depends(get_db)):
    try:
        student = studentDao.get_student_by_id(student_id, db)

        if student:
            return {"message": "查询成功", "code": 200, "data": student}
        else:
            return {"message": "学生不存在", "code": 404, "data": None}
    except Exception as e:
        db.rollback()
    finally:
        db.close()


"""
创建学生
"""
@student_router.post("/students",description="创建学生")
async def create_student(student_data: dict, db=Depends(get_db)):
    try:
        new_student = studentDao.create_student(student_data, db)
        return {"message": "创建成功", "code": 200, "data": new_student}
    except Exception as e:
        db.rollback()
    finally:
        db.close()


"""
更新学生
"""
@student_router.put("/students/{student_id}",description="更新学生")
async def update_student(student_id: int, student_data: dict, db=Depends(get_db)):
    try:
        student = studentDao.update_student(student_id, student_data, db)

        if student:
            return {"message": "更新成功", "code": 200, "data": student}
        else:
            return {"message": "学生不存在", "code": 404, "data": None}
    except Exception as e:
        db.rollback()
    finally:
        db.close()


"""
删除学生（逻辑删除）
"""
@student_router.delete("/students/{student_id}",description="删除学生（逻辑删除）")
async def delete_student(student_id: int, db=Depends(get_db)):
    try:
        student = studentDao.delete_student(student_id, db)

        if student:
            return {"message": "删除成功", "code": 200, "data": None}
        else:
            return {"message": "学生不存在", "code": 404, "data": None}
    except Exception as e:
        db.rollback()
    finally:
        db.close()

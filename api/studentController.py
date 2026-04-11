from fastapi import APIRouter
from fastapi.params import Depends, Query

from dao import studentDao
from db.database import get_db
from schema.studentSchema import StudentCreate,StudentUpdata

stu_router = APIRouter()
#获取全部信息
@stu_router.get("/students")
async def get_student(skip:int,limit:int,db=Depends(get_db)):
    try:
        stus = studentDao.get_student(db, skip, limit)
        if stus and len(stus) > 0:
            return {"code": 200, "message": "查询成功", "data": stus}
        else:
            return {"code": 404, "message": "无数据", "data": []}
    except Exception as e:
        db.rollback()
    finally:
        db.close()

#通过id查询
@stu_router.get("/students/{student_id}")
async def get_student_by_id(student_id:str,db=Depends(get_db)):
    try:
        stu = studentDao.get_student_by_id(db, student_id)
        if stu:
            return {"code": 200, "message":"查询成功","data": stu}
        else:
            return {"code": 404, "message": "无数据", "data": []}
    except Exception as e:
        db.rollback()
    finally:
        db.close()
#多条件查询：通过编号、姓名、班级等条件筛选
@stu_router.get("/students/mul")
async def get_student_by_id(student_id:str=Query(None,description="学生id"),
                            name:str=Query(None,description="学生姓名"),
                            class_id:str=Query(None,description="班级id"),
                            db=Depends(get_db)):
    return "查询成功"
    # try:
    #     stu = studentDao.get_student_by_id(db, student_id)
    #     if stu:
    #         return {"code": 200, "message":"查询成功","data": stu}
    #     else:
    #         return {"code": 404, "message": "无数据", "data": []}
    # except Exception as e:
    #     db.rollback()
    # finally:
    #     db.close()
#添加学生
@stu_router.post("/students")
async def add_student(student:StudentCreate,db=Depends(get_db)):
    try:
        stu = studentDao.add_student(db, student)
        if stu:
            return {"code": 200, "message":"添加成功","data": stu}
        else:
            return {"code": 409, "message": "学生ID已存在", "data": []}
    except Exception as e:
        db.rollback()
        return {"code": 500, "message": f"添加失败: {str(e)}", "data": []}
    finally:
        db.close()

#更新学生信息
@stu_router.put("/students")
async def put_student(student_id:str,student:StudentUpdata,db=Depends(get_db)):
    students = studentDao.update_student(db, student_id,student)
    return {"code": 200, "message": "更新成功", "data": students}

#删除学生
@stu_router.delete("/students")
async def delete_student(student_id:str,db=Depends(get_db)):
    try:
        stu = studentDao.delete_student(db, student_id)
        if stu:
            return {"code": 200, "message": "删除成功", "data": stu}
        else:
            return {"code": 404, "message": "学生ID不存在", "data": []}
    except Exception as e:
        db.rollback()
        return {"code": 500, "message": f"删除失败: {str(e)}", "data": []}
    finally:
        db.close()



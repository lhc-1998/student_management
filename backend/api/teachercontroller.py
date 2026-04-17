from db.database import get_db
from fastapi import APIRouter, Depends
from service.teacherService import TeacherService
from schema.teacherSchema import TeacherCreate, TeacherUpdate, TeacherResponse
from schema.base_response import BaseResponse
from sqlalchemy.orm import Session
from typing import List

teacher_router = APIRouter(prefix="/teachers", tags=["教师管理"])

@teacher_router.get("/", response_model=BaseResponse[List[TeacherResponse]], description="获取教师列表")
async def get_teachers(skip: int = 0, limit: int = 10, role: int = None, db: Session = Depends(get_db)):
    try:
        teachers = TeacherService.get_teachers_list(db, skip=skip, limit=limit, role=role)
        return BaseResponse.success(data=teachers)
    except Exception as e:
        return BaseResponse.error(message=str(e))

@teacher_router.get("/{teacher_id}", response_model=BaseResponse[TeacherResponse], description="获取教师详情")
async def get_teacher(teacher_id: str, db: Session = Depends(get_db)):
    try:
        teacher = TeacherService.get_teacher_by_id(db, teacher_id)
        if teacher:
            return BaseResponse.success(data=teacher)
        return BaseResponse.error(code=404, message="教师不存在")
    except Exception as e:
        return BaseResponse.error(message=str(e))

@teacher_router.post("/", response_model=BaseResponse[TeacherResponse], description="创建教师")
async def create_teacher(teacher: TeacherCreate, db: Session = Depends(get_db)):
    try:
        new_teacher = TeacherService.create_teacher(db=db, teacher=teacher)
        return BaseResponse.success(message="创建成功", data=new_teacher)
    except ValueError as e:
        return BaseResponse.error(code=400, message=str(e))
    except Exception as e:
        return BaseResponse.error(message=str(e))

@teacher_router.put("/{teacher_id}", response_model=BaseResponse[TeacherResponse], description="更新教师信息")
async def update_teacher(teacher_id: str, teacher: TeacherUpdate, db: Session = Depends(get_db)):
    try:
        updated_teacher = TeacherService.update_teacher_info(db, teacher_id, teacher)
        if updated_teacher:
            return BaseResponse.success(message="更新成功", data=updated_teacher)
        return BaseResponse.error(code=404, message="教师不存在")
    except ValueError as e:
        return BaseResponse.error(code=400, message=str(e))
    except Exception as e:
        return BaseResponse.error(message=str(e))

@teacher_router.delete("/{teacher_id}", response_model=BaseResponse, description="删除教师")
async def delete_teacher(teacher_id: str, db: Session = Depends(get_db)):
    try:
        result = TeacherService.delete_teacher(db, teacher_id)
        if result:
            return BaseResponse.success(message="删除成功")
        return BaseResponse.error(code=404, message="教师不存在")
    except ValueError as e:
        return BaseResponse.error(code=400, message=str(e))
    except Exception as e:
        return BaseResponse.error(message=str(e))


@teacher_router.get("/student/{teacher_id}", response_model=BaseResponse, description="教师最新带班信息")
async def get_teacher_by_class(teacher_id: str, db: Session = Depends(get_db)):
    try:
        teacher, cls = TeacherService.get_teacher_with_class_info(db, teacher_id)
        if teacher:
            # 1. 教师转字典
            teacher_dict = {c: v for c, v in teacher.__dict__.items() if not c.startswith('_')}
            # 2. 班级转字典
            class_dict = {c: v for c, v in cls.__dict__.items() if not c.startswith('_')} if cls else None
            # 3. 把班级字典放进教师字典（变量名统一）
            teacher_dict["class_info"] = class_dict
            return BaseResponse.success(data=teacher_dict)
        return BaseResponse.error(code=404, message="教师不存在")
    except Exception as e:
        return BaseResponse.error(message=str(e))

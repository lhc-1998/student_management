from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from db.database import get_db
from dao import classDao
from schema.classSchema import ClassCreate, ClassUpdate, ClassResponse, ClassStatsResponse
from schema.base_response import BaseResponse

class_router = APIRouter(prefix="/classes", tags=["班级模块"])

@class_router.get("/", response_model=BaseResponse[List[ClassResponse]], description="查询班级列表")
async def read_classes(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    try:
        data = classDao.get_classes(db, skip=skip, limit=limit)
        return BaseResponse.success(data=data)
    except Exception as e:
        return BaseResponse.error(message=str(e))

@class_router.get("/stats", response_model=BaseResponse[List[ClassStatsResponse]], description="统计每个班级的人数以及男生女生的人数")
async def read_class_stats(db: Session = Depends(get_db)):
    try:
        data = classDao.get_class_stats(db)
        return BaseResponse.success(data=data)
    except Exception as e:
        return BaseResponse.error(message=str(e))

"""
查询班级信息
"""
@class_router.get("/{class_id}", response_model=BaseResponse[ClassResponse], description="查询班级信息")
async def read_class(class_id: str, db: Session = Depends(get_db)):
    try:
        db_class = classDao.get_class_by_id(db, class_id)
        if db_class is None:
            return BaseResponse.error(code=404, message="班级未找到")
        return BaseResponse.success(data=db_class)
    except Exception as e:
        return BaseResponse.error(message=str(e))

"""
创建班级
"""
@class_router.post("/", response_model=BaseResponse[ClassResponse], description="创建班级")
async def create_class(class_in: ClassCreate, db: Session = Depends(get_db)):
    try:
        db_class = classDao.get_class_by_id(db, class_id=class_in.class_id)
        if db_class:
            return BaseResponse.error(code=400, message="班级ID已注册")
        new_class = classDao.create_class(db=db, class_in=class_in)
        return BaseResponse.success(message="创建成功", data=new_class)
    except Exception as e:
        return BaseResponse.error(message=str(e))

"""
更新班级信息
"""
@class_router.put("/{class_id}", response_model=BaseResponse[ClassResponse], description="更新班级信息")
async def update_class(class_id: str, class_in: ClassUpdate, db: Session = Depends(get_db)):
    try:
        db_class = classDao.get_class_by_id(db, class_id)
        if db_class is None:
            return BaseResponse.error(code=404, message="班级未找到")
        updated_class = classDao.update_class(db=db, db_class=db_class, class_in=class_in)
        return BaseResponse.success(message="更新成功", data=updated_class)
    except Exception as e:
        return BaseResponse.error(message=str(e))

@class_router.delete("/{class_id}", response_model=BaseResponse[ClassResponse], description="删除班级信息")
async def delete_class(class_id: str, db: Session = Depends(get_db)):
    try:
        db_class = classDao.get_class_by_id(db, class_id)
        if db_class is None:
            return BaseResponse.error(code=404, message="班级未找到")
        deleted_class = classDao.delete_class(db=db, db_class=db_class)
        return BaseResponse.success(message="删除成功", data=deleted_class)
    except Exception as e:
        return BaseResponse.error(message=str(e))

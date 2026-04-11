from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from db.database import get_db
from dao import classDao
from schema.classSchema import ClassCreate, ClassUpdate, ClassResponse, ClassStatsResponse

class_router = APIRouter()

@class_router.get("/", response_model=List[ClassResponse], description="查询班级列表")
async def read_classes(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    return classDao.get_classes(db, skip=skip, limit=limit)


@class_router.get("/stats", response_model=List[ClassStatsResponse], description="统计每个班级的人数以及男生女生的人数")
async def read_class_stats(db: Session = Depends(get_db)):
    return classDao.get_class_stats(db)

"""
查询班级信息
"""
@class_router.get("/{class_id}", response_model=ClassResponse, description="查询班级信息")
async def read_class(class_id: str, db: Session = Depends(get_db)):
    db_class = classDao.get_class_by_id(db, class_id)
    if db_class is None:
        raise HTTPException(status_code=404, detail="班级未找到")
    return db_class

"""
创建班级
"""
@class_router.post("/", response_model=ClassResponse, description="创建班级")
async def create_class(class_in: ClassCreate, db: Session = Depends(get_db)):
    db_class = classDao.get_class_by_id(db, class_id=class_in.class_id)
    if db_class:
        raise HTTPException(status_code=400, detail="班级ID已注册")
    return classDao.create_class(db=db, class_in=class_in)

"""
更新班级信息
"""
@class_router.put("/{class_id}", response_model=ClassResponse, description="更新班级信息")
async def update_class(class_id: str, class_in: ClassUpdate, db: Session = Depends(get_db)):
    db_class = classDao.get_class_by_id(db, class_id)
    if db_class is None:
        raise HTTPException(status_code=404, detail="班级未找到")
    return classDao.update_class(db=db, db_class=db_class, class_in=class_in)



@class_router.delete("/{class_id}", response_model=ClassResponse, description="删除班级信息")
async def delete_class(class_id: str, db: Session = Depends(get_db)):
    db_class = classDao.get_class_by_id(db, class_id)
    if db_class is None:
        raise HTTPException(status_code=404, detail="班级未找到")
    return classDao.delete_class(db=db, db_class=db_class)

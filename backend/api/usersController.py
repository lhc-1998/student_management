from db.database import get_db
from fastapi import APIRouter, Depends, HTTPException
from dao import usersDao
from schema.userSchema import UserCreate, UserUpdate, UserResponse
from schema.base_response import BaseResponse
from sqlalchemy.orm import Session
from typing import List

user_router = APIRouter(prefix="/users", tags=["用户管理"])

@user_router.get("/", response_model=BaseResponse[List[UserResponse]])
async def get_users(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    try:
        ls = usersDao.get_users(skip, limit, db)
        return BaseResponse.success(data=ls)
    except Exception as e:
        return BaseResponse.error(message=str(e))

@user_router.get("/{user_id}", response_model=BaseResponse[UserResponse])
async def get_user(user_id: int, db: Session = Depends(get_db)):
    try:
        user = usersDao.get_user_by_id(user_id, db)
        if user:
            return BaseResponse.success(data=user)
        return BaseResponse.error(code=404, message="用户不存在")
    except Exception as e:
        return BaseResponse.error(message=str(e))

@user_router.post("/", response_model=BaseResponse[UserResponse])
async def create_user(user: UserCreate, db: Session = Depends(get_db)):
    try:
        new_user = usersDao.create_user(user, db)
        return BaseResponse.success(message="创建成功", data=new_user)
    except Exception as e:
        return BaseResponse.error(message=str(e))

@user_router.put("/{user_id}", response_model=BaseResponse[UserResponse])
async def update_user(user_id: int, user: UserUpdate, db: Session = Depends(get_db)):
    try:
        updated_user = usersDao.update_user(user_id, user, db)
        if updated_user:
            return BaseResponse.success(message="更新成功", data=updated_user)
        return BaseResponse.error(code=404, message="用户不存在")
    except Exception as e:
        return BaseResponse.error(message=str(e))

@user_router.delete("/{user_id}", response_model=BaseResponse)
async def delete_user(user_id: int, db: Session = Depends(get_db)):
    try:
        result = usersDao.delete_user(user_id, db)
        if result:
            return BaseResponse.success(message="删除成功")
        return BaseResponse.error(code=404, message="用户不存在")
    except Exception as e:
        return BaseResponse.error(message=str(e))
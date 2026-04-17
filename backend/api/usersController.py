from db.database import get_db
from fastapi import APIRouter, Depends
from service import userService
from schema.userSchema import UserCreate, UserUpdate, UserResponse
from schema.base_response import BaseResponse
from sqlalchemy.orm import Session
from typing import List
from core import get_api_logger

logger = get_api_logger()

user_router = APIRouter(prefix="/users", tags=["用户管理"])

@user_router.get("/", response_model=BaseResponse[List[UserResponse]], description="获取用户列表")
async def get_users(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    logger.info(f"查询用户列表，skip={skip}, limit={limit}")
    try:
        ls = userService.UserService.get_users_list(db, skip=skip, limit=limit)
        logger.info(f"成功查询到 {len(ls)} 条用户记录")
        return BaseResponse.success(data=ls)
    except Exception as e:
        logger.error(f"查询用户列表失败: {str(e)}")
        return BaseResponse.error(message=str(e))

@user_router.get("/{user_id}", response_model=BaseResponse[UserResponse], description="获取用户详情")
async def get_user(user_id: int, db: Session = Depends(get_db)):
    logger.info(f"查询用户详情，用户ID={user_id}")
    try:
        user = userService.UserService.get_user_by_id(db, user_id)
        if user:
            logger.info(f"成功查询用户: {user_id}")
            return BaseResponse.success(data=user)
        logger.warning(f"用户不存在: {user_id}")
        return BaseResponse.error(code=404, message="用户不存在")
    except Exception as e:
        logger.error(f"查询用户详情失败: {str(e)}")
        return BaseResponse.error(message=str(e))

@user_router.post("/", response_model=BaseResponse[UserResponse], description="创建用户")
async def create_user(user: UserCreate, db: Session = Depends(get_db)):
    logger.info(f"创建用户，用户名={user.name}")
    try:
        new_user = userService.UserService.create_user(db, user)
        logger.info(f"成功创建用户: {new_user.id}")
        return BaseResponse.success(message="创建成功", data=new_user)
    except ValueError as e:
        logger.warning(f"创建用户失败（参数错误）: {str(e)}")
        return BaseResponse.error(code=400, message=str(e))
    except Exception as e:
        logger.error(f"创建用户失败（系统错误）: {str(e)}")
        return BaseResponse.error(message=str(e))

@user_router.put("/{user_id}", response_model=BaseResponse[UserResponse], description="更新用户信息")
async def update_user(user_id: int, user: UserUpdate, db: Session = Depends(get_db)):
    logger.info(f"更新用户，用户ID={user_id}")
    try:
        updated_user = userService.UserService.update_user(db, user_id, user)
        logger.info(f"成功更新用户: {user_id}")
        return BaseResponse.success(message="更新成功", data=updated_user)
    except ValueError as e:
        logger.warning(f"更新用户失败（参数错误）: {str(e)}")
        return BaseResponse.error(code=400, message=str(e))
    except Exception as e:
        logger.error(f"更新用户失败（系统错误）: {str(e)}")
        return BaseResponse.error(message=str(e))

@user_router.delete("/{user_id}", response_model=BaseResponse, description="删除用户")
async def delete_user(user_id: int, db: Session = Depends(get_db)):
    logger.info(f"删除用户，用户ID={user_id}")
    try:
        userService.UserService.delete_user(db, user_id)
        logger.info(f"成功删除用户: {user_id}")
        return BaseResponse.success(message="删除成功")
    except ValueError as e:
        logger.warning(f"删除用户失败（参数错误）: {str(e)}")
        return BaseResponse.error(code=400, message=str(e))
    except Exception as e:
        logger.error(f"删除用户失败（系统错误）: {str(e)}")
        return BaseResponse.error(message=str(e))
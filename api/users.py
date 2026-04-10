from config.database import get_db
from fastapi import APIRouter, Depends
from dao import usersDao

user_router = APIRouter()

@user_router.get("/users")
async def get_users(skip:int, limit:int, db = Depends(get_db)):
    try:
        ls = users_dao.get_users(db, skip, limit)

        if ls and len(ls) > 0:
            # 应该返回响应体模型
            return { "message": "查询成功", "code": 200, "data": ls }
        else:
            return { "message": "无数据", "code": 404, "data": None }
    except Exception as e:
        db.rollback()
    finally:
        db.close()
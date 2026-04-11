from model.userInfo import User
from sqlalchemy.orm import Session

# 查询的列表
def get_users(skip: int, limit: int, db:Session):
    return db.query(User).offset(skip).limit(limit).all()

# 查询单个的方法

# 增加用户的方法

# 修改用户的方法

# 删除用户的方法

# .........
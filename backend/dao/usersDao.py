from model.userInfo import User
from sqlalchemy.orm import Session
from schema.userSchema import UserCreate, UserUpdate

# 查询的列表
def get_users(skip: int, limit: int, db: Session):
    return db.query(User).filter(User.is_deleted == 0).offset(skip).limit(limit).all()

# 查询单个的方法
def get_user_by_id(user_id: int, db: Session):
    return db.query(User).filter(User.id == user_id, User.is_deleted == 0).first()

# 增加用户的方法
def create_user(user: UserCreate, db: Session):
    db_user = User(
        name=user.name,
        email=user.email,
        password=user.password
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

# 修改用户的方法
def update_user(user_id: int, user: UserUpdate, db: Session):
    db_user = get_user_by_id(user_id, db)
    if db_user:
        update_data = user.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_user, key, value)
        db.commit()
        db.refresh(db_user)
    return db_user

# 删除用户的方法（逻辑删除）
def delete_user(user_id: int, db: Session):
    db_user = get_user_by_id(user_id, db)
    if db_user:
        db_user.is_deleted = 1
        db.commit()
    return db_user
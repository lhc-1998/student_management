"""
用户Service层

负责用户模块的业务逻辑处理。
"""
from sqlalchemy.orm import Session
from dao import usersDao
from schema.userSchema import UserCreate, UserUpdate
from core import get_service_logger

logger = get_service_logger()


class UserService:
    """用户业务逻辑类"""

    @staticmethod
    def get_users_list(db: Session, skip: int = 0, limit: int = 10) -> list:
        """
        获取用户列表

        Args:
            db: 数据库会话
            skip: 跳过记录数
            limit: 返回记录数

        Returns:
            用户列表
        """
        users = usersDao.get_users(skip, limit, db)
        logger.info(f"成功查询到 {len(users)} 条用户记录")
        return users

    @staticmethod
    def get_user_by_id(db: Session, user_id: int):
        """
        根据用户ID获取用户详情

        Args:
            db: 数据库会话
            user_id: 用户ID

        Returns:
            用户信息或None
        """
        user = usersDao.get_user_by_id(user_id, db)
        if not user:
            logger.warning(f"用户不存在: {user_id}")
        return user

    @staticmethod
    def create_user(db: Session, user_in: UserCreate):
        """
        创建新用户

        Args:
            db: 数据库会话
            user_in: 用户创建信息

        Returns:
            创建的用户信息
        """
        user = usersDao.create_user(user_in, db)
        logger.info(f"成功创建用户: 用户ID={user.id}, 用户名={user.name}")
        return user

    @staticmethod
    def update_user(db: Session, user_id: int, user_in: UserUpdate):
        """
        更新用户信息

        Args:
            db: 数据库会话
            user_id: 用户ID
            user_in: 用户更新信息

        Returns:
            更新后的用户信息或None

        Raises:
            ValueError: 用户不存在
        """
        # 检查用户是否存在
        user = usersDao.get_user_by_id(user_id, db)
        if not user:
            logger.warning(f"更新用户失败：用户不存在 - {user_id}")
            raise ValueError("用户不存在")

        # 更新用户
        updated_user = usersDao.update_user(user_id, user_in, db)
        logger.info(f"成功更新用户: 用户ID={user_id}")
        return updated_user

    @staticmethod
    def delete_user(db: Session, user_id: int):
        """
        删除用户（逻辑删除）

        Args:
            db: 数据库会话
            user_id: 用户ID

        Returns:
            删除的用户信息或None

        Raises:
            ValueError: 用户不存在
        """
        # 检查用户是否存在
        user = usersDao.get_user_by_id(user_id, db)
        if not user:
            logger.warning(f"删除用户失败：用户不存在 - {user_id}")
            raise ValueError("用户不存在")

        # 删除用户
        deleted_user = usersDao.delete_user(user_id, db)
        logger.info(f"成功删除用户: 用户ID={user_id}")
        return deleted_user

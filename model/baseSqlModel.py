"""
公共模型基类
包含所有数据模型共有的字段
"""
from sqlalchemy import Column, SmallInteger, DateTime
from sqlalchemy.sql import func
from config.database import Base

class BaseModel(Base):
    """公共基类，包含所有表的公共字段"""
    __abstract__ = True  # 标记为抽象类，不会创建对应的数据库表

    is_deleted = Column(SmallInteger, nullable=False, default=0, server_default='0', comment="逻辑删除，0-未删 1-已删")
    create_time = Column(DateTime, nullable=False, server_default=func.now(), comment="创建时间")
    update_time = Column(DateTime, nullable=False, server_default=func.now(), onupdate=func.now(), comment="更新时间")

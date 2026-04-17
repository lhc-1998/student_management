"""
此文件主要做数据库连接和初始化的操作
"""
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from core import get_db_logger

# 加载环境变量
load_dotenv()

# 获取数据库日志
logger = get_db_logger()

# 从环境变量读取数据库配置
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "project01")

# 构建数据库连接URL
SQL_URL = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# 创建引擎
logger.info(f"初始化数据库连接: {SQL_URL.split('@')[-1]}")
engine = create_engine(SQL_URL)
logger.info("数据库引擎创建成功")

# 得到Base基类
Base = declarative_base()

Session_local = sessionmaker(bind=engine)

# 写一个函数专用来造会话
def get_db():
    db = Session_local()
    try:
        yield db
    finally:
        db.close()

# 创建所有表
def create_tables():
    """创建数据库中所有定义的表"""
    logger.info("开始创建数据库表...")
    Base.metadata.create_all(bind=engine)
    logger.info("数据库表创建完成")

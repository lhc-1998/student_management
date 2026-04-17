"""
日志模块配置
提供统一的日志记录功能
"""
import os
import logging
import sys
from logging.handlers import RotatingFileHandler
from datetime import datetime
from pathlib import Path


class LoggerConfig:
    """日志配置类"""

    # 日志目录
    LOG_DIR = Path(__file__).resolve().parent.parent / "logs"
    
    # 日志格式
    LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s"
    DATE_FORMAT = "%Y-%m-%d %H:%M:%S"
    
    # 日志文件最大大小（10MB）
    MAX_BYTES = 10 * 1024 * 1024
    
    # 保留的日志文件备份数量
    BACKUP_COUNT = 5
    
    # 日志级别
    LOG_LEVEL = logging.INFO
    
    @classmethod
    def ensure_log_dir(cls):
        """确保日志目录存在"""
        cls.LOG_DIR.mkdir(parents=True, exist_ok=True)
    
    @classmethod
    def get_log_filename(cls, name: str = None) -> str:
        """获取日志文件名"""
        if name:
            return str(cls.LOG_DIR / f"{name}.log")
        return str(cls.LOG_DIR / "app.log")
    
    @classmethod
    def get_error_log_filename(cls) -> str:
        """获取错误日志文件名"""
        return str(cls.LOG_DIR / "error.log")
    
    @classmethod
    def setup_logger(cls, name: str = None, level: int = None) -> logging.Logger:
        """
        配置并返回logger实例
        
        Args:
            name: logger名称，如果为None则使用根logger
            level: 日志级别，如果为None则使用默认配置
            
        Returns:
            配置好的logger实例
        """
        # 确保日志目录存在
        cls.ensure_log_dir()
        
        # 获取或创建logger
        logger = logging.getLogger(name)
        
        # 避免重复添加handler
        if logger.handlers:
            return logger
        
        # 设置日志级别
        logger.setLevel(level or cls.LOG_LEVEL)
        logger.propagate = False  # 防止日志传播到父logger
        
        # 创建格式化器
        formatter = logging.Formatter(cls.LOG_FORMAT, datefmt=cls.DATE_FORMAT)
        
        # 控制台处理器
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(level or cls.LOG_LEVEL)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
        
        # 文件处理器（所有级别）
        log_file = cls.get_log_filename(name)
        file_handler = RotatingFileHandler(
            log_file,
            maxBytes=cls.MAX_BYTES,
            backupCount=cls.BACKUP_COUNT,
            encoding='utf-8'
        )
        file_handler.setLevel(level or cls.LOG_LEVEL)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
        
        # 错误日志处理器（ERROR及以上级别）
        error_handler = RotatingFileHandler(
            cls.get_error_log_filename(),
            maxBytes=cls.MAX_BYTES,
            backupCount=cls.BACKUP_COUNT,
            encoding='utf-8'
        )
        error_handler.setLevel(logging.ERROR)
        error_handler.setFormatter(formatter)
        logger.addHandler(error_handler)
        
        return logger


# 便捷函数
def get_logger(name: str = None) -> logging.Logger:
    """
    获取logger实例的便捷函数
    
    Args:
        name: logger名称，建议使用 __name__
        
    Returns:
        logger实例
        
    Examples:
        >>> logger = get_logger(__name__)
        >>> logger.info("这是一条信息")
        >>> logger.error("这是一条错误")
    """
    return LoggerConfig.setup_logger(name)


# 预配置的常用logger
def get_api_logger() -> logging.Logger:
    """获取API层logger"""
    return get_logger("api")


def get_service_logger() -> logging.Logger:
    """获取Service层logger"""
    return get_logger("service")


def get_repository_logger() -> logging.Logger:
    """获取Repository层logger"""
    return get_logger("repository")


def get_db_logger() -> logging.Logger:
    """获取数据库logger"""
    return get_logger("database")


def get_app_logger() -> logging.Logger:
    """获取应用主logger"""
    return get_logger("app")

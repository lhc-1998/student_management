"""
数据访问层（Data Access Object）

该模块包含所有与数据库交互的 DAO 类，
负责执行 SQL 查询和数据库操作。
"""

from . import classDao
from . import classCourseDao
from . import courseDao
from . import employmentDao
from . import scoreDao
from . import studentDao
from . import teacherDao
from . import usersDao

__all__ = [
    'classDao',
    'classCourseDao',
    'courseDao',
    'employmentDao',
    'scoreDao',
    'studentDao',
    'teacherDao',
    'usersDao'
]

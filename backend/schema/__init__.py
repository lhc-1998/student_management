"""
数据验证模型（Schema）

该模块包含所有 Pydantic 模型，用于请求验证和响应序列化。
"""

from .base_response import BaseResponse
from .classCourseSchema import ClassCourseCreate, ClassCourseUpdate, ClassCourseResponse, ClassCourseFilter
from .classSchema import ClassCreate, ClassUpdate, ClassResponse
from .courseSchema import CourseCreate, CourseUpdate, CourseResponse
from .employmentSchema import EmploymentCreate, EmploymentUpdate, EmploymentResponse
from .scoreSchema import ScoreCreate, ScoreUpdate, ScoreResponse
from .studentSchema import StudentCreate, StudentUpdate, StudentResponse
from .teacherSchema import TeacherCreate, TeacherUpdate, TeacherResponse
from .userSchema import UserCreate, UserUpdate, UserResponse

__all__ = [
    'BaseResponse',
    'ClassCourseCreate', 'ClassCourseUpdate', 'ClassCourseResponse', 'ClassCourseFilter',
    'ClassCreate', 'ClassUpdate', 'ClassResponse',
    'CourseCreate', 'CourseUpdate', 'CourseResponse',
    'EmploymentCreate', 'EmploymentUpdate', 'EmploymentResponse',
    'ScoreCreate', 'ScoreUpdate', 'ScoreResponse',
    'StudentCreate', 'StudentUpdate', 'StudentResponse',
    'TeacherCreate', 'TeacherUpdate', 'TeacherResponse',
    'UserCreate', 'UserUpdate', 'UserResponse'
]

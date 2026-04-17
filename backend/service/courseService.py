"""
课程Service层

负责课程模块的业务逻辑处理。
"""
from sqlalchemy.orm import Session
from dao import courseDao
from schema.courseSchema import CourseCreate, CourseUpdate
from core import get_service_logger

logger = get_service_logger()


class CourseService:
    """课程业务逻辑类"""

    @staticmethod
    def get_courses_list(db: Session, skip: int = 0, limit: int = 10) -> list:
        """
        获取课程列表

        Args:
            db: 数据库会话
            skip: 跳过记录数
            limit: 返回记录数

        Returns:
            课程列表
        """
        courses = courseDao.get_courses(skip, limit, db)
        logger.info(f"成功查询到 {len(courses)} 条课程记录")
        return courses

    @staticmethod
    def get_course_by_id(db: Session, course_id: str):
        """
        根据课程ID获取课程详情

        Args:
            db: 数据库会话
            course_id: 课程ID

        Returns:
            课程信息或None
        """
        course = courseDao.get_course_by_course_id(course_id, db)
        if not course:
            logger.warning(f"课程不存在: {course_id}")
        return course

    @staticmethod
    def create_course(db: Session, course_in: CourseCreate):
        """
        创建新课程

        Args:
            db: 数据库会话
            course_in: 课程创建信息

        Returns:
            创建的课程信息

        Raises:
            ValueError: 课程ID已存在
        """
        # 验证课程ID是否已存在
        exist = courseDao.get_course_by_course_id(course_in.course_id, db)
        if exist:
            logger.warning(f"创建课程失败：该课程ID已存在 - {course_in.course_id}")
            raise ValueError("该课程ID已存在")

        # 创建课程
        course = courseDao.create_course(course_in, db)
        logger.info(f"成功创建课程: 课程ID={course.course_id}, 课程名称={course.course_name}")
        return course

    @staticmethod
    def update_course(db: Session, course_id: str, course_in: CourseUpdate):
        """
        更新课程信息

        Args:
            db: 数据库会话
            course_id: 课程ID
            course_in: 课程更新信息

        Returns:
            更新后的课程信息或None

        Raises:
            ValueError: 课程不存在
        """
        # 检查课程是否存在
        course = courseDao.get_course_by_course_id(course_id, db)
        if not course:
            logger.warning(f"更新课程失败：课程不存在 - {course_id}")
            raise ValueError("课程不存在")

        # 更新课程
        updated_course = courseDao.update_course(course_id, course_in, db)
        logger.info(f"成功更新课程: 课程ID={course_id}")
        return updated_course

    @staticmethod
    def delete_course(db: Session, course_id: str):
        """
        删除课程（逻辑删除）

        Args:
            db: 数据库会话
            course_id: 课程ID

        Returns:
            删除的课程信息或None

        Raises:
            ValueError: 课程不存在
        """
        # 检查课程是否存在
        course = courseDao.get_course_by_course_id(course_id, db)
        if not course:
            logger.warning(f"删除课程失败：课程不存在 - {course_id}")
            raise ValueError("课程不存在")

        # 删除课程
        deleted_course = courseDao.delete_course(course_id, db)
        logger.info(f"成功删除课程: 课程ID={course_id}")
        return deleted_course

"""
班级课程Service层

负责班级课程关联模块的业务逻辑处理。
"""
from sqlalchemy.orm import Session
from dao import classCourseDao
from schema.classCourseSchema import ClassCourseCreate, ClassCourseUpdate, ClassCourseFilter
from core import get_service_logger

logger = get_service_logger()


class ClassCourseService:
    """班级课程业务逻辑类"""

    @staticmethod
    def get_class_courses_list(db: Session, skip: int = 0, limit: int = 10) -> list:
        """
        获取班级课程关联列表

        Args:
            db: 数据库会话
            skip: 跳过记录数
            limit: 返回记录数

        Returns:
            班级课程关联列表
        """
        class_courses = classCourseDao.get_class_courses(db, skip, limit)
        logger.info(f"成功查询到 {len(class_courses)} 条班级课程关联记录")
        return class_courses

    @staticmethod
    def get_class_course_by_class_and_course(db: Session, class_id: str, course_id: str):
        """
        根据班级ID和课程ID获取班级课程关联详情

        Args:
            db: 数据库会话
            class_id: 班级ID
            course_id: 课程ID

        Returns:
            班级课程关联信息或None
        """
        class_course = classCourseDao.get_class_course_by_class_and_course(db, class_id, course_id)
        if not class_course:
            logger.warning(f"班级课程关联不存在: 班级ID={class_id}, 课程ID={course_id}")
        return class_course

    @staticmethod
    def get_class_courses_by_class(db: Session, class_id: str) -> list:
        """
        获取班级的所有课程关联

        Args:
            db: 数据库会话
            class_id: 班级ID

        Returns:
            班级课程关联列表
        """
        class_courses = classCourseDao.get_class_courses_by_class_id(db, class_id)
        logger.info(f"班级 {class_id} 拥有 {len(class_courses)} 个课程关联")
        return class_courses

    @staticmethod
    def get_class_courses_by_course(db: Session, course_id: str) -> list:
        """
        获取课程的所有班级关联

        Args:
            db: 数据库会话
            course_id: 课程ID

        Returns:
            班级课程关联列表
        """
        class_courses = classCourseDao.get_class_courses_by_course_id(db, course_id)
        logger.info(f"课程 {course_id} 关联到 {len(class_courses)} 个班级")
        return class_courses

    @staticmethod
    def create_class_course(db: Session, class_course_in: ClassCourseCreate):
        """
        创建班级课程关联

        Args:
            db: 数据库会话
            class_course_in: 班级课程关联创建信息

        Returns:
            创建的班级课程关联信息

        Raises:
            ValueError: 教师类型不符合要求或关联已存在
        """
        # 检查关联是否已存在
        exist = classCourseDao.get_class_course_by_class_and_course(
            db, class_course_in.class_id, class_course_in.course_id
        )
        if exist:
            logger.warning(f"创建班级课程关联失败：该关联已存在 - 班级ID={class_course_in.class_id}, 课程ID={class_course_in.course_id}")
            raise ValueError("该班级课程关联已存在")

        # 创建班级课程关联
        class_course = classCourseDao.create_class_course(
            db,
            class_course_in.class_id,
            class_course_in.course_id,
            class_course_in.teacher_id,
            class_course_in.start_time,
            class_course_in.end_time
        )
        logger.info(f"成功创建班级课程关联: 班级ID={class_course.class_id}, 课程ID={class_course.course_id}")
        return class_course

    @staticmethod
    def update_class_course(db: Session, class_id: str, course_id: str, class_course_in: ClassCourseUpdate):
        """
        更新班级课程关联

        Args:
            db: 数据库会话
            class_id: 班级ID
            course_id: 课程ID
            class_course_in: 班级课程关联更新信息

        Returns:
            更新后的班级课程关联信息或None

        Raises:
            ValueError: 班级课程关联不存在
        """
        # 检查班级课程关联是否存在
        class_course = classCourseDao.get_class_course_by_class_and_course(db, class_id, course_id)
        if not class_course:
            logger.warning(f"更新班级课程关联失败：关联不存在 - 班级ID={class_id}, 课程ID={course_id}")
            raise ValueError("班级课程关联不存在")

        # 更新班级课程关联
        updated_class_course = classCourseDao.update_class_course(
            db,
            class_id,
            course_id,
            class_course_in.class_id,
            class_course_in.course_id,
            class_course_in.teacher_id,
            class_course_in.start_time,
            class_course_in.end_time
        )
        logger.info(f"成功更新班级课程关联: 班级ID={class_id}, 课程ID={course_id}")
        return updated_class_course

    @staticmethod
    def delete_class_course(db: Session, class_id: str, course_id: str):
        """
        删除班级课程关联（逻辑删除）

        Args:
            db: 数据库会话
            class_id: 班级ID
            course_id: 课程ID

        Returns:
            删除的班级课程关联信息或None

        Raises:
            ValueError: 班级课程关联不存在
        """
        # 检查班级课程关联是否存在
        class_course = classCourseDao.get_class_course_by_class_and_course(db, class_id, course_id)
        if not class_course:
            logger.warning(f"删除班级课程关联失败：关联不存在 - 班级ID={class_id}, 课程ID={course_id}")
            raise ValueError("班级课程关联不存在")

        # 删除班级课程关联
        deleted_class_course = classCourseDao.delete_class_course(db, class_id, course_id)
        logger.info(f"成功删除班级课程关联: 班级ID={class_id}, 课程ID={course_id}")
        return deleted_class_course

    @staticmethod
    def batch_create_class_courses(db: Session, class_courses: list) -> list:
        """
        批量创建班级课程关联

        Args:
            db: 数据库会话
            class_courses: 班级课程关联创建信息列表

        Returns:
            创建的班级课程关联信息列表

        Raises:
            ValueError: 教师类型不符合要求或时间逻辑错误
        """
        # 验证时间逻辑合理性
        for course_data in class_courses:
            if course_data.get('start_time') and course_data.get('end_time'):
                if course_data['start_time'] >= course_data['end_time']:
                    logger.warning(f"批量创建班级课程关联失败：开始时间必须小于结束时间")
                    raise ValueError('开始时间必须小于结束时间')

        # 批量创建
        created_courses = classCourseDao.batch_create_class_courses(db, class_courses)
        logger.info(f"成功批量创建 {len(created_courses)} 条班级课程关联记录")
        return created_courses

    @staticmethod
    def batch_update_class_courses(db: Session, class_courses: list) -> list:
        """
        批量更新班级课程关联

        Args:
            db: 数据库会话
            class_courses: 班级课程关联更新信息列表

        Returns:
            更新的班级课程关联信息列表

        Raises:
            ValueError: 班级课程关联不存在或时间逻辑错误
        """
        # 验证时间逻辑合理性
        for course_data in class_courses:
            start_time = course_data.get('start_time')
            end_time = course_data.get('end_time')
            if start_time and end_time:
                if start_time >= end_time:
                    logger.warning(f"批量更新班级课程关联失败：开始时间必须小于结束时间")
                    raise ValueError('开始时间必须小于结束时间')

        # 批量更新
        updated_courses = classCourseDao.batch_update_class_courses(db, class_courses)
        logger.info(f"成功批量更新 {len(updated_courses)} 条班级课程关联记录")
        return updated_courses

    @staticmethod
    def batch_delete_class_courses(db: Session, class_course_pairs: list) -> list:
        """
        批量删除班级课程关联

        Args:
            db: 数据库会话
            class_course_pairs: 班级课程关联对列表 [{'class_id': str, 'course_id': str}]

        Returns:
            删除的班级课程关联信息列表
        """
        deleted_courses = classCourseDao.batch_delete_class_courses(db, class_course_pairs)
        logger.info(f"成功批量删除 {len(deleted_courses)} 条班级课程关联记录")
        return deleted_courses

    @staticmethod
    def filter_class_courses(db: Session, filters: ClassCourseFilter) -> list:
        """
        按条件筛选班级课程关联

        Args:
            db: 数据库会话
            filters: 筛选条件

        Returns:
            符合条件的班级课程关联列表
        """
        # 将Pydantic模型转换为字典
        filter_dict = filters.model_dump(exclude_none=True)
        class_courses = classCourseDao.get_class_courses_by_filters(db, filter_dict)
        logger.info(f"成功筛选到 {len(class_courses)} 条符合条件班级课程关联记录")
        return class_courses

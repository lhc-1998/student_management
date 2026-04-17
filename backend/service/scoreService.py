"""
成绩Service层

负责成绩模块的业务逻辑处理。
"""
from sqlalchemy.orm import Session
from dao import scoreDao, courseDao
from schema.scoreSchema import ScoreCreate, ScoreUpdate
from core import get_service_logger

logger = get_service_logger()


class ScoreService:
    """成绩业务逻辑类"""

    @staticmethod
    def get_scores_list(db: Session, skip: int = 0, limit: int = 10) -> list:
        """
        获取成绩列表

        Args:
            db: 数据库会话
            skip: 跳过记录数
            limit: 返回记录数

        Returns:
            成绩列表
        """
        scores = scoreDao.get_scores(skip, limit, db)
        logger.info(f"成功查询到 {len(scores)} 条成绩记录")
        return scores

    @staticmethod
    def get_score_by_id(db: Session, score_id: int):
        """
        根据成绩ID获取成绩详情

        Args:
            db: 数据库会话
            score_id: 成绩ID

        Returns:
            成绩信息或None
        """
        score = scoreDao.get_score_by_id(score_id, db)
        if not score:
            logger.warning(f"成绩不存在: {score_id}")
        return score

    @staticmethod
    def get_scores_by_student(db: Session, student_id: str) -> list:
        """
        获取学生的所有成绩

        Args:
            db: 数据库会话
            student_id: 学生ID

        Returns:
            成绩列表
        """
        scores = scoreDao.get_scores_by_student(student_id, db)
        logger.info(f"学生 {student_id} 拥有 {len(scores)} 条成绩记录")
        return scores

    @staticmethod
    def create_score(db: Session, score_in: ScoreCreate):
        """
        创建新成绩

        Args:
            db: 数据库会话
            score_in: 成绩创建信息

        Returns:
            创建的成绩信息

        Raises:
            ValueError: 学生或课程不存在
        """
        # 验证学生是否存在
        student_exist = scoreDao.get_student_by_student_id(score_in.student_id, db)
        if not student_exist:
            logger.warning(f"创建成绩失败：该学生ID不存在 - {score_in.student_id}")
            raise ValueError("该学生ID不存在")

        # 验证课程是否存在
        course_exist = courseDao.get_course_by_course_id(score_in.course_id, db)
        if not course_exist:
            logger.warning(f"创建成绩失败：该课程ID不存在 - {score_in.course_id}")
            raise ValueError("该课程ID不存在")

        # 创建成绩
        score = scoreDao.create_score(score_in, db)
        logger.info(f"成功创建成绩: 学生ID={score.student_id}, 课程ID={score.course_id}, 分数={score.score}")
        return score

    @staticmethod
    def update_score(db: Session, score_id: int, score_in: ScoreUpdate):
        """
        更新成绩信息

        Args:
            db: 数据库会话
            score_id: 成绩ID
            score_in: 成绩更新信息

        Returns:
            更新后的成绩信息或None

        Raises:
            ValueError: 成绩不存在
        """
        # 检查成绩是否存在
        score = scoreDao.get_score_by_id(score_id, db)
        if not score:
            logger.warning(f"更新成绩失败：成绩不存在 - {score_id}")
            raise ValueError("成绩不存在")

        # 更新成绩
        updated_score = scoreDao.update_score(score_id, score_in, db)
        logger.info(f"成功更新成绩: 成绩ID={score_id}")
        return updated_score

    @staticmethod
    def delete_score(db: Session, score_id: int):
        """
        删除成绩（逻辑删除）

        Args:
            db: 数据库会话
            score_id: 成绩ID

        Returns:
            删除的成绩信息或None

        Raises:
            ValueError: 成绩不存在
        """
        # 检查成绩是否存在
        score = scoreDao.get_score_by_id(score_id, db)
        if not score:
            logger.warning(f"删除成绩失败：成绩不存在 - {score_id}")
            raise ValueError("成绩不存在")

        # 删除成绩
        deleted_score = scoreDao.delete_score(score_id, db)
        logger.info(f"成功删除成绩: 成绩ID={score_id}")
        return deleted_score

    @staticmethod
    def get_score_stats(db: Session) -> list:
        """
        获取成绩分布统计

        Args:
            db: 数据库会话

        Returns:
            成绩分布统计数据
        """
        # 从数据库获取所有成绩
        from model.scoreInfo import GradeReport
        scores = db.query(GradeReport).filter(GradeReport.is_deleted == 0).all()

        # 初始化成绩区间计数
        ranges = [
            {"range": "0-60", "count": 0},
            {"range": "60-70", "count": 0},
            {"range": "70-80", "count": 0},
            {"range": "80-90", "count": 0},
            {"range": "90-100", "count": 0}
        ]

        # 统计每个区间的成绩数量
        for score in scores:
            if score.score < 60:
                ranges[0]["count"] += 1
            elif score.score < 70:
                ranges[1]["count"] += 1
            elif score.score < 80:
                ranges[2]["count"] += 1
            elif score.score < 90:
                ranges[3]["count"] += 1
            else:
                ranges[4]["count"] += 1

        logger.info(f"成功获取成绩统计，总记录数: {len(scores)}")
        return ranges

    @staticmethod
    def get_scores_above_threshold(db: Session, threshold: float) -> list:
        """
        获取指定分数以上的学生

        Args:
            db: 数据库会话
            threshold: 分数阈值

        Returns:
            符合条件的学生列表

        Raises:
            ValueError: 阈值参数无效
        """
        # 验证阈值参数
        if threshold < 0 or threshold > 100:
            logger.warning(f"获取高分学生失败：阈值必须在0到100之间 - {threshold}")
            raise ValueError("阈值必须在0到100之间")

        result = scoreDao.get_scores_above_threshold(threshold, db)
        logger.info(f"成功获取分数高于 {threshold} 的学生 {len(result)} 人")
        return result

    @staticmethod
    def get_students_below_threshold(db: Session, score_threshold: float, count_threshold: int) -> list:
        """
        获取指定次数以上不及格的学生

        Args:
            db: 数据库会话
            score_threshold: 分数阈值
            count_threshold: 次数阈值

        Returns:
            符合条件的学生列表

        Raises:
            ValueError: 阈值参数无效
        """
        # 验证阈值参数
        if score_threshold < 0 or score_threshold > 100:
            logger.warning(f"获取不及格学生失败：分数阈值必须在0到100之间 - {score_threshold}")
            raise ValueError("分数阈值必须在0到100之间")
        if count_threshold < 1:
            logger.warning(f"获取不及格学生失败：次数阈值必须大于等于1 - {count_threshold}")
            raise ValueError("次数阈值必须大于等于1")

        result = scoreDao.get_students_below_threshold(score_threshold, count_threshold, db)
        logger.info(f"成功获取不及格次数超过 {count_threshold} 次的学生 {len(result)} 人")
        return result

    @staticmethod
    def get_class_average_score(db: Session, class_id: str, exam_sequence: str) -> float:
        """
        获取班级某次考试的平均分

        Args:
            db: 数据库会话
            class_id: 班级ID
            exam_sequence: 考试次序

        Returns:
            班级平均分
        """
        average_score = scoreDao.get_class_average_score(class_id, exam_sequence, db)
        logger.info(f"班级 {class_id} 在考试 {exam_sequence} 中的平均分为 {average_score}")
        return average_score

    @staticmethod
    def get_all_class_average_scores(db: Session) -> list:
        """
        获取所有班级的平均分

        Args:
            db: 数据库会话

        Returns:
            班级平均分列表
        """
        result = scoreDao.get_class_average_scores(db)
        logger.info(f"成功获取 {len(result)} 个班级的平均分数据")
        return result

    @staticmethod
    def get_student_exam_count(db: Session, student_id: str, min_score: float = None, max_score: float = None) -> dict:
        """
        获取学生的考试次数，并根据分数筛选

        Args:
            db: 数据库会话
            student_id: 学生ID
            min_score: 最低分数（可选）
            max_score: 最高分数（可选）

        Returns:
            考试统计信息
        """
        result = scoreDao.get_student_exam_count(student_id, db, min_score, max_score)
        logger.info(f"学生 {student_id} 共参加考试 {result['total_exams']} 次")
        return result

    @staticmethod
    def get_students_with_all_scores_above_threshold(db: Session, threshold: float) -> list:
        """
        获取所有考试成绩均达到指定分数阈值以上的学生

        Args:
            db: 数据库会话
            threshold: 分数阈值

        Returns:
            符合条件的学生列表
        """
        result = scoreDao.get_students_with_all_scores_above_threshold(threshold, db)
        logger.info(f"成功获取所有成绩均高于 {threshold} 的学生 {len(result)} 人")
        return result

    @staticmethod
    def get_score_by_multi_conditions(db: Session, student_id: str, course_id: str = None,
                                     exam_sequence: str = None, skip: int = 0, limit: int = 10) -> list:
        """
        多条件查询成绩

        Args:
            db: 数据库会话
            student_id: 学生ID（必填）
            course_id: 课程ID（可选）
            exam_sequence: 考试次序（可选）
            skip: 跳过记录数
            limit: 返回记录数

        Returns:
            成绩列表
        """
        scores = scoreDao.get_score_by_multi_condt(student_id, course_id, exam_sequence, skip, limit, db)
        logger.info(f"成功查询到 {len(scores)} 条符合条件成绩记录")
        return scores

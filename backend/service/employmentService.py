"""
就业Service层

负责就业模块的业务逻辑处理和统计分析。
"""
from sqlalchemy.orm import Session
from sqlalchemy import func
from dao import employmentDao, studentDao, classDao
from schema.employmentSchema import EmploymentCreate, EmploymentUpdate
from model.employmentInfo import EmploymentInfo
from model.studentsInfo import StudentsInfo
from model.classInfo import ClassesInfo
from core import get_service_logger
from datetime import datetime

logger = get_service_logger()

# 常量定义
TOP_SALARY_LIMIT = 5  # 薪资排名显示数量


class EmploymentService:
    """就业业务逻辑类"""

    @staticmethod
    def get_employments_list(db: Session, skip: int = 0, limit: int = 10) -> list:
        """
        获取就业列表

        Args:
            db: 数据库会话
            skip: 跳过记录数
            limit: 返回记录数

        Returns:
            就业列表
        """
        employments = employmentDao.get_employments(skip, limit, db)
        logger.info(f"成功查询到 {len(employments)} 条就业记录")
        return employments

    @staticmethod
    def get_employment_by_id(db: Session, employment_id: int):
        """
        根据就业ID获取就业详情

        Args:
            db: 数据库会话
            employment_id: 就业ID

        Returns:
            就业信息或None
        """
        employment = employmentDao.get_employment_by_id(employment_id, db)
        if not employment:
            logger.warning(f"就业信息不存在: {employment_id}")
        return employment

    @staticmethod
    def create_employment(db: Session, employment_in: EmploymentCreate):
        """
        创建新就业信息

        Args:
            db: 数据库会话
            employment_in: 就业创建信息

        Returns:
            创建的就业信息

        Raises:
            ValueError: 学生不存在或已存在就业信息
        """
        # 验证学生是否存在
        student = studentDao.get_stu_by_stuid(db, employment_in.student_id)
        if not student:
            logger.warning(f"创建就业失败：学生不存在 - {employment_in.student_id}")
            raise ValueError("学生不存在")

        # 检查学生是否已有就业信息
        exist = employmentDao.get_employment_by_student_id(employment_in.student_id, db)
        if exist:
            logger.warning(f"创建就业失败：该学生已存在就业信息 - {employment_in.student_id}")
            raise ValueError("该学生已存在就业信息")

        # 创建就业信息
        employment = employmentDao.create_employment(employment_in, db)
        logger.info(f"成功创建就业信息: 学生ID={employment.student_id}")
        return employment

    @staticmethod
    def update_employment(db: Session, employment_id: int, employment_in: EmploymentUpdate):
        """
        更新就业信息

        Args:
            db: 数据库会话
            employment_id: 就业ID
            employment_in: 就业更新信息

        Returns:
            更新后的就业信息或None

        Raises:
            ValueError: 就业信息不存在
        """
        # 检查就业信息是否存在
        employment = employmentDao.get_employment_by_id(employment_id, db)
        if not employment:
            logger.warning(f"更新就业信息失败：就业信息不存在 - {employment_id}")
            raise ValueError("就业信息不存在")

        # 更新就业信息
        updated_employment = employmentDao.update_employment(employment_id, employment_in, db)
        logger.info(f"成功更新就业信息: 就业ID={employment_id}")
        return updated_employment

    @staticmethod
    def delete_employment(db: Session, employment_id: int):
        """
        删除就业信息（逻辑删除）

        Args:
            db: 数据库会话
            employment_id: 就业ID

        Returns:
            删除的就业信息或None

        Raises:
            ValueError: 就业信息不存在
        """
        # 检查就业信息是否存在
        employment = employmentDao.get_employment_by_id(employment_id, db)
        if not employment:
            logger.warning(f"删除就业信息失败：就业信息不存在 - {employment_id}")
            raise ValueError("就业信息不存在")

        # 删除就业信息
        deleted_employment = employmentDao.delete_employment(employment_id, db)
        logger.info(f"成功删除就业信息: 就业ID={employment_id}")
        return deleted_employment

    @staticmethod
    def get_salary_stats(db: Session, sort: str = "desc") -> list:
        """
        获取薪资排名统计

        Args:
            db: 数据库会话
            sort: 排序方式（desc=降序，asc=升序）

        Returns:
            薪资排名列表
        """
        # 联合查询获取学生姓名和薪资
        employment_data = db.query(
            StudentsInfo.name,
            EmploymentInfo.salary
        ).join(
            StudentsInfo, EmploymentInfo.student_id == StudentsInfo.student_id
        ).filter(
            EmploymentInfo.is_deleted == 0,
            StudentsInfo.is_deleted == 0,
            EmploymentInfo.salary.isnot(None)
        )

        if sort.lower() == "asc":
            query = employment_data.order_by(EmploymentInfo.salary.asc())  # 升序（低→高）
        else:
            query = employment_data.order_by(EmploymentInfo.salary.desc())  # 降序（高→低，默认）

        # 取前TOP_SALARY_LIMIT条
        employment_data = query.limit(TOP_SALARY_LIMIT).all()

        # 转换为所需格式
        result = [{"name": name, "salary": salary} for name, salary in employment_data]

        logger.info(f"成功获取薪资排名统计，共 {len(result)} 条")
        return result

    @staticmethod
    def get_employment_duration(db: Session) -> list:
        """
        统计每个学生的就业时长

        Args:
            db: 数据库会话

        Returns:
            学生就业时长列表
        """
        # 联合查询获取学生姓名、班级、offer下发时间
        employment_data = db.query(
            StudentsInfo.name,
            ClassesInfo.class_name,
            EmploymentInfo.offer_date
        ).join(
            StudentsInfo, EmploymentInfo.student_id == StudentsInfo.student_id
        ).outerjoin(
            ClassesInfo, StudentsInfo.class_id == ClassesInfo.class_id
        ).filter(
            EmploymentInfo.is_deleted == 0,
            StudentsInfo.is_deleted == 0,
            ClassesInfo.is_deleted == 0,
            EmploymentInfo.offer_date.isnot(None)
        ).all()

        # 转换为所需格式，并计算就业时长
        result = []
        current_date = datetime.now()
        for name, class_name, offer_date in employment_data:
            # 计算就业时长（天数）
            duration = (current_date - offer_date).days if offer_date else None

            result.append({
                "name": name,
                "class_name": class_name,
                "offer_date": offer_date.strftime('%Y-%m-%d') if offer_date else None,
                "duration_days": duration
            })

        logger.info(f"成功获取学生就业时长统计，共 {len(result)} 条")
        return result

    @staticmethod
    def get_class_employment_duration(db: Session) -> list:
        """
        统计每个班级的就业时长

        Args:
            db: 数据库会话

        Returns:
            班级就业时长统计列表
        """
        # 首先获取所有班级
        all_classes = db.query(ClassesInfo.class_name).filter(ClassesInfo.is_deleted == 0).all()
        class_names = [cls.class_name for cls in all_classes]

        # 联合查询获取班级名称、offer下发时间
        employment_data = db.query(
            ClassesInfo.class_name,
            EmploymentInfo.offer_date
        ).join(
            StudentsInfo, EmploymentInfo.student_id == StudentsInfo.student_id
        ).outerjoin(
            ClassesInfo, StudentsInfo.class_id == ClassesInfo.class_id
        ).filter(
            EmploymentInfo.is_deleted == 0,
            StudentsInfo.is_deleted == 0,
            ClassesInfo.is_deleted == 0,
            EmploymentInfo.offer_date.isnot(None)
        ).all()

        # 按班级分组，计算每个班级的平均就业时长
        class_duration = {}
        current_date = datetime.now()
        for class_name, offer_date in employment_data:
            # 计算就业时长（天数）
            duration = (current_date - offer_date).days if offer_date else None
            if duration:
                if class_name not in class_duration:
                    class_duration[class_name] = []
                class_duration[class_name].append(duration)

        # 计算每个班级的平均就业时长，确保所有班级都被包含
        result = []
        for class_name in class_names:
            durations = class_duration.get(class_name, [])
            avg_duration = sum(durations) / len(durations) if durations else 0
            result.append({
                "class_name": class_name,
                "average_duration_days": round(avg_duration, 2),
                "total_students": len(durations)
            })

        logger.info(f"成功获取班级就业时长统计，共 {len(result)} 个班级")
        return result

    @staticmethod
    def get_avg_salary(db: Session):
        """
        获取已就业学员平均薪资

        Args:
            db: 数据库会话

        Returns:
            平均薪资或None

        Raises:
            ValueError: 暂无就业信息
        """
        avg_salary = employmentDao.get_avg_salary(db)
        if avg_salary:
            logger.info(f"成功获取平均薪资: {round(avg_salary, 2)}")
            return round(avg_salary, 2)
        logger.warning("暂无就业信息")
        raise ValueError("暂无就业信息")

"""
学生Service层 - 负责业务逻辑处理和参数验证
"""
from sqlalchemy.orm import Session
from dao import studentDao
from model.studentsInfo import StudentsInfo
from model.teacherInfo import TeacherRole
from model.teacherInfo import TeacherInfo
from model.classInfo import ClassesInfo
from schema.studentSchema import StudentCreate, StudentUpdate
from core import get_service_logger
import datetime

logger = get_service_logger()


class StudentService:
    """学生业务逻辑处理"""

    @staticmethod
    def generate_student_id(db: Session) -> str:
        """生成新的学生ID"""
        max_student_id = studentDao.get_max_student_id(db)
        current_year = datetime.datetime.now().year

        # 今年没有ID，生成新自增ID
        if not max_student_id:
            return f"S{current_year}001"

        # 从最大学号里取出年份和序号
        year_part = max_student_id[1:5]
        seq_part = max_student_id[5:]

        # 如果最大学号的年份 == 当前年份 → 序号+1
        if year_part == str(current_year):
            new_seq = int(seq_part) + 1
            return f"S{current_year}{new_seq:03d}"

        # 否则是新的一年 → 从001开始
        else:
            return f"S{current_year}001"

    @staticmethod
    def validate_class_exists(db: Session, class_id: str) -> tuple[bool, str]:
        """验证班级是否存在"""
        classes = db.query(ClassesInfo).filter(
            ClassesInfo.class_id == class_id,
            ClassesInfo.is_deleted == 0
        ).first()
        if not classes:
            return False, "班级不存在"
        return True, ""

    @staticmethod
    def validate_advisor_role(db: Session, advisor_id: str) -> tuple[bool, str]:
        """验证顾问教师类型是否符合要求"""
        if not advisor_id:
            return True, ""
        teacher = db.query(TeacherInfo).filter(
            TeacherInfo.teacher_id == advisor_id,
            TeacherInfo.is_deleted == 0
        ).first()
        if not teacher:
            return False, "顾问教师不存在"
        if teacher.role != TeacherRole.CONSULTANT.code:
            return False, "教师类型必须为顾问"
        return True, ""

    @staticmethod
    def add_related_info(db: Session, student):
        """为学生对象添加关联信息（班级名称、顾问教师姓名）"""
        if not student:
            return student

        # 添加班级名称
        if student.class_id:
            class_info = db.query(ClassesInfo).filter(
                ClassesInfo.class_id == student.class_id,
                ClassesInfo.is_deleted == 0
            ).first()
            if class_info:
                student.class_name = class_info.class_name
            else:
                student.class_name = None

        # 添加顾问老师名字
        if student.advisor_id:
            teacher = db.query(TeacherInfo).filter(
                TeacherInfo.teacher_id == student.advisor_id,
                TeacherInfo.is_deleted == 0
            ).first()
            if teacher:
                student.advisor_name = teacher.name
            else:
                student.advisor_name = None

        return student

    @staticmethod
    def get_students_list(db: Session, skip: int = 0, limit: int = 10) -> list:
        """获取学生列表，添加关联信息"""
        students = studentDao.get_students(db, skip=skip, limit=limit)
        return [StudentService.add_related_info(db, student) for student in students]

    @staticmethod
    def get_student_by_id(db: Session, student_id: str):
        """根据学生ID获取学生信息"""
        student = studentDao.get_stu_by_stuid(db, student_id)
        return StudentService.add_related_info(db, student)

    @staticmethod
    def create_student(db: Session, student_in: StudentCreate):
        """创建学生"""
        # 验证班级ID
        valid, message = StudentService.validate_class_exists(db, student_in.class_id)
        if not valid:
            logger.warning(f"创建学生失败：{message}, 班级ID={student_in.class_id}")
            raise ValueError(message)

        # 验证顾问教师类型
        if student_in.advisor_id:
            valid, message = StudentService.validate_advisor_role(db, student_in.advisor_id)
            if not valid:
                logger.warning(f"创建学生失败：{message}, 顾问教师ID={student_in.advisor_id}")
                raise ValueError(message)

        # 生成学生ID
        student_id = StudentService.generate_student_id(db)
        logger.info(f"生成新学号: {student_id}")

        # 转成字典，再手动加入 student_id
        student_dict = student_in.model_dump()
        student_dict["student_id"] = student_id

        # 创建学生
        student = studentDao.create_student(db=db, stu_id=student_id, student_in=student_in)
        logger.info(f"成功创建学生: 学号={student_id}, 姓名={student_in.name}")
        return student

    @staticmethod
    def update_student_info(db: Session, student_id: str, student_in: StudentUpdate):
        """更新学生信息"""
        # 先查询学生是否存在
        db_student = studentDao.get_stu_by_stuid(db, student_id)
        if not db_student:
            logger.warning(f"更新学生信息失败：学生ID不存在, 学号={student_id}")
            raise ValueError("学生ID不存在")

        # 验证老师ID是否存在
        update_data = student_in.model_dump(exclude_unset=True)
        if 'class_id' in update_data:
            valid, message = StudentService.validate_class_exists(db, update_data['class_id'])
            if not valid:
                logger.warning(f"更新学生信息失败：{message}, 学号={student_id}, 班级ID={update_data['class_id']}")
                raise ValueError(message)

        # 验证顾问教师类型
        if 'advisor_id' in update_data:
            valid, message = StudentService.validate_advisor_role(db, update_data['advisor_id'])
            if not valid:
                logger.warning(f"更新学生信息失败：{message}, 学号={student_id}, 顾问教师ID={update_data['advisor_id']}")
                raise ValueError(message)

        logger.info(f"更新学生信息: 学号={student_id}, 更新字段={list(update_data.keys())}")
        updated_student = studentDao.update_student(db=db, db_student=db_student, student_in=student_in)
        logger.info(f"成功更新学生信息: 学号={student_id}")
        return updated_student

    @staticmethod
    def delete_student(db: Session, student_id: str):
        """删除学生（逻辑删除）"""
        db_student = studentDao.get_stu_by_stuid(db, student_id)
        if not db_student:
            logger.warning(f"删除学生失败：学生ID不存在, 学号={student_id}")
            raise ValueError("学生ID不存在")
        logger.info(f"删除学生: 学号={student_id}, 姓名={db_student.name}")
        deleted_student = studentDao.delete_student(db=db, db_student=db_student)
        logger.info(f"成功删除学生: 学号={student_id}")
        return deleted_student

    @staticmethod
    def query_students(db: Session, filters: dict) -> list:
        """多条件查询学生"""
        students = studentDao.query_students(db, filters)
        # 添加关联信息
        return [StudentService.add_related_info(db, student) for student in students]

    @staticmethod
    def get_gender_count(db: Session) -> tuple[int, int]:
        """获取性别统计"""
        return studentDao.get_gender_count(db)

    @staticmethod
    def get_class_statistics(db: Session) -> list:
        """获取班级统计数据"""
        return studentDao.get_class_stats(db)

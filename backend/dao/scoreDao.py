from model.scoreInfo import GradeReport
from model.studentsInfo import StudentsInfo
from sqlalchemy.orm import Session
from sqlalchemy import func
from schema.scoreSchema import ScoreCreate, ScoreUpdate

def get_scores(skip: int, limit: int, db: Session):
    return db.query(GradeReport).filter(GradeReport.is_deleted == 0).offset(skip).limit(limit).all()

def get_score_by_id(id: int, db: Session):
    return db.query(GradeReport).filter(GradeReport.id == id, GradeReport.is_deleted == 0).first()

def get_scores_by_student(student_id: str, db: Session):
    return db.query(GradeReport).filter(GradeReport.student_id == student_id, GradeReport.is_deleted == 0).all()

def get_student_by_student_id(student_id: str, db: Session):
    return db.query(StudentsInfo).filter(StudentsInfo.student_id == student_id, StudentsInfo.is_deleted == 0).all()

def get_class_average_score(class_id: str, exam_sequence: str, db: Session):
    """获取班级某次考试的平均分"""
    # 首先获取该班级的所有学生ID
    students = db.query(StudentsInfo.student_id).filter(
        StudentsInfo.class_id == class_id,
        StudentsInfo.is_deleted == 0
    ).all()

    if not students:
        return 0.0

    # 提取学生ID列表
    student_ids = [student.student_id for student in students]

    # 计算这些学生在该次考试中的平均分
    average_score = db.query(func.avg(GradeReport.score)).filter(
        GradeReport.student_id.in_(student_ids),
        GradeReport.exam_sequence == exam_sequence,
        GradeReport.is_deleted == 0
    ).scalar()

    return float(average_score) if average_score else 0.0

def get_student_exam_count(student_id: str, db: Session, min_score=None, max_score=None):
    """获取学生的考试次数，并根据分数筛选"""
    query = db.query(GradeReport).filter(
        GradeReport.student_id == student_id,
        GradeReport.is_deleted == 0
    )

    # 根据分数范围筛选
    if min_score is not None:
        query = query.filter(GradeReport.score >= min_score)
    if max_score is not None:
        query = query.filter(GradeReport.score <= max_score)

    # 获取符合条件的考试记录
    exams = query.all()

    return {
        "total_exams": len(exams),
        "exams": exams
    }

def get_class_average_scores(db: Session):
    """获取所有班级的平均分"""
    # 使用SQL的GROUP BY子句来实现更高效的查询
    # 连接GradeReport分数表和StudentsInfo学生表表，按班级ID和考试序次分组，计算平均分

    result = db.query(
        StudentsInfo.class_id,
        GradeReport.exam_sequence,
        func.avg(GradeReport.score).label('average_score')
    ).join(
        StudentsInfo, GradeReport.student_id == StudentsInfo.student_id
    ).filter(
        GradeReport.is_deleted == 0,
        StudentsInfo.is_deleted == 0
    ).group_by(
        StudentsInfo.class_id,
        GradeReport.exam_sequence
    ).all()

    output = []
    for item in result:
        output.append({
            "class_id": item.class_id,
            "exam_sequence": item.exam_sequence,
            "average_score": float(item.average_score)
        })
    return output

def create_score(score: ScoreCreate, db: Session):
    db_score = GradeReport(
        student_id=score.student_id,
        course_id=score.course_id,
        exam_sequence=score.exam_sequence,
        score=score.score
    )
    db.add(db_score)
    db.commit()
    db.refresh(db_score)
    return db_score

def update_score(id: int, score: ScoreUpdate, db: Session):
    db_score = get_score_by_id(id, db)
    if db_score:
        update_data = score.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_score, key, value)
        db.commit()
        db.refresh(db_score)
    return db_score

def delete_score(id: int, db: Session):
    db_score = get_score_by_id(id, db)
    if db_score:
        db_score.is_deleted = 1
        db.commit()
    return db_score

def get_students_with_all_scores_above_threshold(threshold: float, db: Session):
    """获取所有考试成绩均达到指定分数阈值以上的学生"""
    # 获取所有学生ID
    students = db.query(StudentsInfo).filter(StudentsInfo.is_deleted == 0).all()

    if not students:
        return []

    result = []
    for student in students:
        # 获取该学生的所有考试记录
        scores = db.query(GradeReport).filter(
            GradeReport.student_id == student.student_id,
            GradeReport.is_deleted == 0
        ).all()

        # 检查该学生是否有考试记录
        if not scores:
            continue

        # 检查所有考试成绩是否都不低于阈值
        all_above_threshold = all(score.score >= threshold for score in scores)

        if all_above_threshold:
            # 构建学生信息和考试记录
            student_info = {
                "student_id": student.student_id,
                "name": student.name,
                "class_id": student.class_id,
                "exams": [
                    {
                        "id": score.id,
                        "course_id": score.course_id,
                        "exam_sequence": score.exam_sequence,
                        "score": score.score,
                        "create_time": score.create_time,
                        "update_time": score.update_time
                    }
                    for score in scores
                ]
            }
            result.append(student_info)

    return result

def get_students_below_threshold(score_threshold: float = 60, count_threshold: int = 2, db: Session = None):
    """获取指定次数以上不及格的学生"""
    # 统计每个学生的不及格次数
    fail_count = db.query(
        GradeReport.student_id,
        func.count(GradeReport.id).label("fail_count")
    ).filter(
        GradeReport.score < score_threshold,
        GradeReport.is_deleted == 0
    ).group_by(
        GradeReport.student_id
    ).having(
        func.count(GradeReport.id) >= count_threshold
    ).subquery()

    # 获取不及格次数大于等于指定阈值的学生信息和成绩
    scores = db.query(
        GradeReport.student_id,
        StudentsInfo.name,
        StudentsInfo.class_id,
        GradeReport.score
    ).join(
        StudentsInfo, GradeReport.student_id == StudentsInfo.student_id
    ).join(
        fail_count, GradeReport.student_id == fail_count.c.student_id
    ).filter(
        GradeReport.score < score_threshold,
        GradeReport.is_deleted == 0,
        StudentsInfo.is_deleted == 0
    ).all()

    # 转换为字典列表
    result = [
        {
            "student_id": score.student_id,
            "name": score.name,
            "class_id": score.class_id,
            "score": score.score
        }
        for score in scores
    ]

    return result


def get_scores_above_threshold(threshold: float, db: Session):
    """获取指定分数以上的学生"""
    # 获取指定分数以上的成绩，并关联学生信息
    scores = db.query(
        GradeReport.student_id,
        StudentsInfo.name,
        GradeReport.score
    ).join(
        StudentsInfo, GradeReport.student_id == StudentsInfo.student_id
    ).filter(
        GradeReport.score >= threshold,
        GradeReport.is_deleted == 0,
        StudentsInfo.is_deleted == 0
    ).all()

    # 转换为字典列表
    result = [
        {
            "student_id": score.student_id,
            "name": score.name,
            "score": score.score
        }
        for score in scores
    ]

    return result


def get_score_by_multi_condt(student_id,course_id:str,exam_sequence:str,skip:int,limit:int,db: Session):
    # 构建查询条件
    query = db.query(GradeReport).filter(GradeReport.is_deleted == 0)

    # 如果同时提供了三个条件，查询同时满足这三个条件的记录
    if student_id and course_id and exam_sequence:
        query = query.filter(GradeReport.student_id == student_id,
                             GradeReport.course_id == course_id,
                             GradeReport.exam_sequence.like(f"%{exam_sequence.strip()}%"))
    # 如果同时提供了student_id和course_id，查询同时满足这两个条件的记录
    elif student_id and course_id:
        query = query.filter(GradeReport.student_id == student_id,
                             GradeReport.course_id == course_id)
    # 如果同时提供了student_id和exam_sequence，查询同时满足这两个条件的记录
    elif student_id and exam_sequence:
        query = query.filter(GradeReport.student_id == student_id,
                             GradeReport.exam_sequence.like(f"%{exam_sequence.strip()}%"))
    # 如果同时提供了course_id和exam_sequence，查询同时满足这两个条件的记录
    elif course_id and exam_sequence:
        query = query.filter(GradeReport.course_id == course_id,
                             GradeReport.exam_sequence.like(f"%{exam_sequence.strip()}%"))
    # 如果只提供了student_id，只根据student_id查询
    elif student_id:
        query = query.filter(GradeReport.student_id == student_id)
    # 如果只提供了course_id，只根据course_id查询
    elif course_id:
        query = query.filter(GradeReport.course_id == course_id)
    # 如果只提供了exam_sequence，只根据exam_sequence查询
    elif exam_sequence:
        query = query.filter(GradeReport.exam_sequence.like(f"%{exam_sequence.strip()}%"))

    # 执行查询并返回结果
    stu_sco = query.offset(skip).limit(limit).all()
    return stu_sco
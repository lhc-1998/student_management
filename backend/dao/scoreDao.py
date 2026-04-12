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
    # 获取所有班级ID
    classes = db.query(StudentsInfo.class_id).distinct().filter(
        StudentsInfo.is_deleted == 0
    ).all()
    
    if not classes:
        return []
    
    # 提取班级ID列表
    class_ids = [cls.class_id for cls in classes]
    
    # 获取所有考试序次
    exam_sequences = db.query(GradeReport.exam_sequence).distinct().filter(
        GradeReport.is_deleted == 0
    ).all()
    
    if not exam_sequences:
        return []
    
    # 提取考试序次列表
    exam_sequence_list = [es.exam_sequence for es in exam_sequences]
    
    # 计算每个班级在每次考试中的平均分
    result = []
    for class_id in class_ids:
        for exam_sequence in exam_sequence_list:
            average_score = get_class_average_score(class_id, exam_sequence, db)
            if average_score > 0:
                result.append({
                    "class_id": class_id,
                    "exam_sequence": exam_sequence,
                    "average_score": average_score
                })
    
    return result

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

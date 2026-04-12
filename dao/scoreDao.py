from model.scoreInfo import GradeReport
from sqlalchemy.orm import Session
from schema.scoreSchema import ScoreCreate, ScoreUpdate

def get_scores(skip: int, limit: int, db: Session):
    return db.query(GradeReport).filter(GradeReport.is_deleted == 0).offset(skip).limit(limit).all()

def get_score_by_id(id: int, db: Session):
    return db.query(GradeReport).filter(GradeReport.id == id, GradeReport.is_deleted == 0).first()

def get_scores_by_student(student_id: str, db: Session):
    return db.query(GradeReport).filter(GradeReport.student_id == student_id, GradeReport.is_deleted == 0).all()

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

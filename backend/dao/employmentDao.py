from model.employmentInfo import EmploymentInfo
from sqlalchemy.orm import Session
from sqlalchemy import func
from schema.employmentSchema import EmploymentCreate, EmploymentUpdate

def get_employments(skip: int, limit: int, db: Session):
    return db.query(EmploymentInfo).filter(EmploymentInfo.is_deleted == 0).offset(skip).limit(limit).all()

def get_employment_by_id(id: int, db: Session):
    return db.query(EmploymentInfo).filter(EmploymentInfo.id == id, EmploymentInfo.is_deleted == 0).first()

def get_employment_by_student_id(student_id: str, db: Session):
    return db.query(EmploymentInfo).filter(EmploymentInfo.student_id == student_id, EmploymentInfo.is_deleted == 0).first()

def create_employment(employment: EmploymentCreate, db: Session):
    db_employment = EmploymentInfo(
        student_id=employment.student_id,
        employment_open_date=employment.employment_open_date,
        offer_date=employment.offer_date,
        company_name=employment.company_name,
        salary=employment.salary
    )
    db.add(db_employment)
    db.commit()
    db.refresh(db_employment)
    return db_employment

def update_employment(id: int, employment: EmploymentUpdate, db: Session):
    db_employment = get_employment_by_id(id, db)
    if db_employment:
        update_data = employment.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_employment, key, value)
        db.commit()
        db.refresh(db_employment)
    return db_employment

def delete_employment(id: int, db: Session):
    db_employment = get_employment_by_id(id, db)
    if db_employment:
        db_employment.is_deleted = 1
        db.commit()
    return db_employment


def get_avg_salary(db: Session):
    return db.query(func.avg(EmploymentInfo.salary)).filter( EmploymentInfo.is_deleted == 0).scalar()
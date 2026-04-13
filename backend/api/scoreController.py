from db.database import get_db
from fastapi import APIRouter, Depends, Query
from dao import scoreDao, courseDao
from schema.scoreSchema import ScoreCreate, ScoreUpdate, ScoreResponse
from schema.base_response import BaseResponse
from sqlalchemy.orm import Session
from typing import List
from model.scoreInfo import GradeReport
from model.studentsInfo import StudentsInfo

score_router = APIRouter(prefix="/scores", tags=["成绩管理"])

@score_router.get("/", response_model=BaseResponse[List[ScoreResponse]], description="获取成绩列表")
async def get_scores(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    try:
        ls = scoreDao.get_scores(skip, limit, db)
        return BaseResponse.success(data=ls)
    except Exception as e:
        return BaseResponse.error(message=str(e))

@score_router.get("/stats", response_model=BaseResponse[List[dict]], description="获取成绩分布统计")
async def get_score_stats(db: Session = Depends(get_db)):
    try:
        # 从数据库获取所有成绩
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
        
        return BaseResponse.success(data=ranges)
    except Exception as e:
        return BaseResponse.error(message=str(e))

@score_router.get("/above/{threshold}", response_model=BaseResponse[List[dict]], description="获取指定分数以上的学生")
async def get_scores_above_threshold(threshold: float = 80, db: Session = Depends(get_db)):
    try:
        # 验证阈值参数
        if threshold < 0 or threshold > 100:
            return BaseResponse.error(code=400, message="阈值必须在0到100之间")

        result = scoreDao.get_scores_above_threshold(threshold, db)
        
        return BaseResponse.success(data=result)
    except Exception as e:
        return BaseResponse.error(message=str(e))

@score_router.get("/below/{score_threshold}/{count_threshold}", response_model=BaseResponse[List[dict]], description="获取指定次数以上不及格的学生")
async def get_scores_below_threshold(score_threshold: float = 60, count_threshold: int = 2, db: Session = Depends(get_db)):
    try:
        # 验证阈值参数
        if score_threshold < 0 or score_threshold > 100:
            return BaseResponse.error(code=400, message="分数阈值必须在0到100之间")
        if count_threshold < 1:
            return BaseResponse.error(code=400, message="次数阈值必须大于等于1")
        
        # 调用DAO方法获取数据
        result = scoreDao.get_students_below_threshold(score_threshold, count_threshold, db)
        
        return BaseResponse.success(data=result)
    except Exception as e:
        return BaseResponse.error(message=str(e))

@score_router.get("/student/{student_id}", response_model=BaseResponse[List[ScoreResponse]], description="获取学生的所有成绩")
async def get_student_scores(student_id: str, db: Session = Depends(get_db)):
    try:
        ls = scoreDao.get_scores_by_student(student_id, db)
        return BaseResponse.success(data=ls)
    except Exception as e:
        return BaseResponse.error(message=str(e))

@score_router.get("/class-average-all", response_model=BaseResponse[List[dict]], description="统计每次考试每个班级的平均分")
async def get_all_class_average_scores(db: Session = Depends(get_db)):
    try:
        result = scoreDao.get_class_average_scores(db)
        return BaseResponse.success(data=result)
    except Exception as e:
        return BaseResponse.error(message=str(e))

@score_router.get("/{id}", response_model=BaseResponse[ScoreResponse], description="获取单个成绩")
async def get_score(id: int, db: Session = Depends(get_db)):
    try:
        score = scoreDao.get_score_by_id(id, db)
        if score:
            return BaseResponse.success(data=score)
        return BaseResponse.error(code=404, message="成绩不存在")
    except Exception as e:
        return BaseResponse.error(message=str(e))

# @score_router.post("/", response_model=BaseResponse[ScoreResponse], description="创建新成绩")
# async def create_score(score: ScoreCreate, db: Session = Depends(get_db)):
#     try:
#         new_score = scoreDao.create_score(score, db)
#         return BaseResponse.success(message="创建成功", data=new_score)
#     except Exception as e:
#         return BaseResponse.error(message=str(e))
# 创建新成绩
@score_router.post("/", response_model=BaseResponse[ScoreResponse], description="创建新成绩")
async def create_score(score: ScoreCreate, db: Session = Depends(get_db)):
    #新增学生存在性判断
    try:
        stu_exist = scoreDao.get_student_by_student_id(score.student_id, db)
        if not stu_exist:
            return BaseResponse.success(message="该学生id不存在")
        sco_exist = courseDao.get_course_by_course_id(score.course_id, db)
        if not sco_exist:
            return BaseResponse.success(message="该课程id不存在")
        ###原有功能
        new_score = scoreDao.create_score(score, db)
        return BaseResponse.success(message="创建成功", data=new_score)
    except Exception as e:
        return BaseResponse.error(message=str(e))

@score_router.put("/{id}", response_model=BaseResponse[ScoreResponse], description="更新成绩")
async def update_score(id: int, score: ScoreUpdate, db: Session = Depends(get_db)):
    try:
        updated_score = scoreDao.update_score(id, score, db)
        if updated_score:
            return BaseResponse.success(message="更新成功", data=updated_score)
        return BaseResponse.error(code=404, message="成绩不存在")
    except Exception as e:
        return BaseResponse.error(message=str(e))


@score_router.delete("/{id}", response_model=BaseResponse, description="删除成绩")
async def delete_score(id: int, db: Session = Depends(get_db)):
    try:
        result = scoreDao.delete_score(id, db)
        if result:
            return BaseResponse.success(message="删除成功")
        return BaseResponse.error(code=404, message="成绩不存在")
    except Exception as e:
        return BaseResponse.error(message=str(e))

@score_router.get("/class/average", response_model=BaseResponse[dict], description="获取班级某次考试的平均分")
async def get_class_average_score(class_id: str, exam_sequence: str, db: Session = Depends(get_db)):
    try:
        average_score = scoreDao.get_class_average_score(class_id, exam_sequence, db)
        return BaseResponse.success(data={
            "class_id": class_id,
            "exam_sequence": exam_sequence,
            "average_score": average_score
        })
    except Exception as e:
        return BaseResponse.error(message=str(e))

@score_router.get("/student/exams", response_model=BaseResponse[dict], description="获取学生的考试次数，并根据分数筛选")
async def get_student_exam_count(student_id: str, min_score: float = None, max_score: float = None, db: Session = Depends(get_db)):
    try:
        result = scoreDao.get_student_exam_count(student_id, db, min_score, max_score)
        return BaseResponse.success(data=result)
    except Exception as e:
        return BaseResponse.error(message=str(e))

@score_router.get("/class-average", response_model=BaseResponse[List[dict]], description="获取所有班级的平均分")
async def get_class_average_scores(db: Session = Depends(get_db)):
    try:
        result = scoreDao.get_class_average_scores(db)
        return BaseResponse.success(data=result)
    except Exception as e:
        return BaseResponse.error(message=str(e))

@score_router.get("/students/above-threshold", response_model=BaseResponse[List[dict]], description="获取所有考试成绩均达到指定分数阈值以上的学生")
async def get_students_above_threshold(threshold: float, db: Session = Depends(get_db)):
    try:
        result = scoreDao.get_students_with_all_scores_above_threshold(threshold, db)
        return BaseResponse.success(data=result)
    except Exception as e:
        return BaseResponse.error(message=str(e))


#多条件查询
@score_router.get("/mults/",response_model=BaseResponse[List[ScoreResponse]], description="多条件查询")
async def get_score_mults(
                            student_id:str= Query(...,description="学生ID"),
                            course_id:str = Query(None,description="课程ID"),
                            exam_sequence = Query(None,description="考试次序，如周测、月测"),
                            skip: int = 0,
                            limit: int = 10,
                            db=Depends(get_db)):
    try:
        ls = scoreDao.get_score_by_multi_condt(student_id,course_id,exam_sequence,skip,limit,db)
        return BaseResponse.success(data=ls)
    except Exception as e:
        return BaseResponse.error(message=str(e))
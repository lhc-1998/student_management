from db.database import get_db
from fastapi import APIRouter, Depends, Query
from schema.scoreSchema import ScoreCreate, ScoreUpdate, ScoreResponse
from schema.base_response import BaseResponse
from sqlalchemy.orm import Session
from typing import List
from service.scoreService import ScoreService
from core import get_api_logger

score_router = APIRouter(prefix="/scores", tags=["成绩管理"])
logger = get_api_logger()

@score_router.get("/", response_model=BaseResponse[List[ScoreResponse]], description="获取成绩列表")
async def get_scores(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    logger.info(f"获取成绩列表，skip={skip}, limit={limit}")
    try:
        ls = ScoreService.get_scores_list(db, skip, limit)
        return BaseResponse.success(data=ls)
    except Exception as e:
        logger.error(f"获取成绩列表失败: {str(e)}")
        return BaseResponse.error(message=str(e))

@score_router.get("/stats", response_model=BaseResponse[List[dict]], description="获取成绩分布统计")
async def get_score_stats(db: Session = Depends(get_db)):
    logger.info("获取成绩分布统计")
    try:
        ranges = ScoreService.get_score_stats(db)
        return BaseResponse.success(data=ranges)
    except Exception as e:
        logger.error(f"获取成绩分布统计失败: {str(e)}")
        return BaseResponse.error(message=str(e))

@score_router.get("/above/{threshold}", response_model=BaseResponse[List[dict]], description="获取指定分数以上的学生")
async def get_scores_above_threshold(threshold: float, db: Session = Depends(get_db)):
    logger.info(f"获取分数高于 {threshold} 的学生")
    try:
        result = ScoreService.get_scores_above_threshold(db, threshold)
        return BaseResponse.success(data=result)
    except ValueError as e:
        logger.warning(f"获取高分学生失败: {str(e)}")
        return BaseResponse.error(code=400, message=str(e))
    except Exception as e:
        logger.error(f"获取高分学生失败: {str(e)}")
        return BaseResponse.error(message=str(e))

@score_router.get("/below/{score_threshold}/{count_threshold}", response_model=BaseResponse[List[dict]], description="获取指定次数以上不及格的学生")
async def get_scores_below_threshold(score_threshold: float, count_threshold: int, db: Session = Depends(get_db)):
    logger.info(f"获取不及格次数超过 {count_threshold} 次的学生（分数阈值：{score_threshold}）")
    try:
        result = ScoreService.get_students_below_threshold(db, score_threshold, count_threshold)
        return BaseResponse.success(data=result)
    except ValueError as e:
        logger.warning(f"获取不及格学生失败: {str(e)}")
        return BaseResponse.error(code=400, message=str(e))
    except Exception as e:
        logger.error(f"获取不及格学生失败: {str(e)}")
        return BaseResponse.error(message=str(e))

@score_router.get("/student/{student_id}", response_model=BaseResponse[List[ScoreResponse]], description="获取学生的所有成绩")
async def get_student_scores(student_id: str, db: Session = Depends(get_db)):
    logger.info(f"获取学生 {student_id} 的所有成绩")
    try:
        ls = ScoreService.get_scores_by_student(db, student_id)
        return BaseResponse.success(data=ls)
    except Exception as e:
        logger.error(f"获取学生成绩失败: {str(e)}")
        return BaseResponse.error(message=str(e))

@score_router.get("/{id}", response_model=BaseResponse[ScoreResponse], description="获取单个成绩")
async def get_score(id: int, db: Session = Depends(get_db)):
    logger.info(f"获取成绩详情，ID={id}")
    try:
        score = ScoreService.get_score_by_id(db, id)
        if score:
            return BaseResponse.success(data=score)
        return BaseResponse.error(code=404, message="成绩不存在")
    except Exception as e:
        logger.error(f"获取成绩详情失败: {str(e)}")
        return BaseResponse.error(message=str(e))

@score_router.post("/", response_model=BaseResponse[ScoreResponse], description="创建新成绩")
async def create_score(score: ScoreCreate, db: Session = Depends(get_db)):
    logger.info(f"创建成绩，学生ID={score.student_id}, 课程ID={score.course_id}")
    try:
        new_score = ScoreService.create_score(db, score)
        return BaseResponse.success(message="创建成功", data=new_score)
    except ValueError as e:
        logger.warning(f"创建成绩失败: {str(e)}")
        return BaseResponse.error(code=400, message=str(e))
    except Exception as e:
        logger.error(f"创建成绩失败: {str(e)}")
        return BaseResponse.error(message=str(e))

@score_router.put("/{id}", response_model=BaseResponse[ScoreResponse], description="更新成绩")
async def update_score(id: int, score: ScoreUpdate, db: Session = Depends(get_db)):
    logger.info(f"更新成绩，ID={id}")
    try:
        updated_score = ScoreService.update_score(db, id, score)
        if updated_score:
            return BaseResponse.success(message="更新成功", data=updated_score)
        return BaseResponse.error(code=404, message="成绩不存在")
    except ValueError as e:
        logger.warning(f"更新成绩失败: {str(e)}")
        return BaseResponse.error(code=400, message=str(e))
    except Exception as e:
        logger.error(f"更新成绩失败: {str(e)}")
        return BaseResponse.error(message=str(e))


@score_router.delete("/{id}", response_model=BaseResponse, description="删除成绩")
async def delete_score(id: int, db: Session = Depends(get_db)):
    logger.info(f"删除成绩，ID={id}")
    try:
        result = ScoreService.delete_score(db, id)
        if result:
            return BaseResponse.success(message="删除成功")
        return BaseResponse.error(code=404, message="成绩不存在")
    except ValueError as e:
        logger.warning(f"删除成绩失败: {str(e)}")
        return BaseResponse.error(code=400, message=str(e))
    except Exception as e:
        logger.error(f"删除成绩失败: {str(e)}")
        return BaseResponse.error(message=str(e))

@score_router.get("/class/average", response_model=BaseResponse[dict], description="获取班级某次考试的平均分")
async def get_class_average_score(class_id: str, exam_sequence: str, db: Session = Depends(get_db)):
    logger.info(f"获取班级 {class_id} 在考试 {exam_sequence} 中的平均分")
    try:
        average_score = ScoreService.get_class_average_score(db, class_id, exam_sequence)
        return BaseResponse.success(data={
            "class_id": class_id,
            "exam_sequence": exam_sequence,
            "average_score": average_score
        })
    except Exception as e:
        logger.error(f"获取班级平均分失败: {str(e)}")
        return BaseResponse.error(message=str(e))

@score_router.get("/student/exams", response_model=BaseResponse[dict], description="获取学生的考试次数，并根据分数筛选")
async def get_student_exam_count(student_id: str, min_score: float = None, max_score: float = None, db: Session = Depends(get_db)):
    logger.info(f"获取学生 {student_id} 的考试统计（分数范围：{min_score}-{max_score}）")
    try:
        result = ScoreService.get_student_exam_count(db, student_id, min_score, max_score)
        return BaseResponse.success(data=result)
    except Exception as e:
        logger.error(f"获取学生考试统计失败: {str(e)}")
        return BaseResponse.error(message=str(e))

@score_router.get("/class-average", response_model=BaseResponse[List[dict]], description="获取所有班级的平均分")
async def get_class_average_scores(db: Session = Depends(get_db)):
    logger.info("获取所有班级的平均分")
    try:
        result = ScoreService.get_all_class_average_scores(db)
        return BaseResponse.success(data=result)
    except Exception as e:
        logger.error(f"获取班级平均分失败: {str(e)}")
        return BaseResponse.error(message=str(e))

@score_router.get("/students/above-threshold", response_model=BaseResponse[List[dict]], description="获取所有考试成绩均达到指定分数阈值以上的学生")
async def get_students_above_threshold(threshold: float, db: Session = Depends(get_db)):
    logger.info(f"获取所有成绩均高于 {threshold} 的学生")
    try:
        result = ScoreService.get_students_with_all_scores_above_threshold(db, threshold)
        return BaseResponse.success(data=result)
    except Exception as e:
        logger.error(f"获取高分学生失败: {str(e)}")
        return BaseResponse.error(message=str(e))


#多条件查询
@score_router.get("/mults/",response_model=BaseResponse[List[ScoreResponse]], description="多条件查询")
async def get_score_mults(
                            student_id:str= Query(...,description="学生ID"),
                            course_id:str = Query(None,description="课程ID"),
                            exam_sequence: str = Query(None,description="考试次序，如周测、月测"),
                            skip: int = 0,
                            limit: int = 10,
                            db=Depends(get_db)):
    logger.info(f"多条件查询成绩，学生ID={student_id}, 课程ID={course_id}, 考试次序={exam_sequence}")
    try:
        ls = ScoreService.get_score_by_multi_conditions(db, student_id, course_id, exam_sequence, skip, limit)
        return BaseResponse.success(data=ls)
    except Exception as e:
        logger.error(f"多条件查询成绩失败: {str(e)}")
        return BaseResponse.error(message=str(e))
from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware

from api import studentController, classController, usersController, teacherController, courseController, employmentController, scoreController, classCourseController

from db.database import create_tables
from core import get_app_logger

# 获取应用日志
logger = get_app_logger()

app = FastAPI()

@app.get("/")
async def root():
    """根路径API"""
    return {
        "message": "Welcome to Student Management System API",
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc"
    }

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 允许所有HTTP地址访问
    allow_credentials=True,  # 允许发送凭据（cookies、认证头部等）
    allow_methods=["*"],  # 允许所有HTTP方法
    # 或指定方法：allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"]
    allow_headers=["*"],  # 允许所有HTTP头部
    # 或指定头部：allow_headers=["Authorization", "Content-Type"]
)

# 创建数据库表
logger.info("正在创建数据库表...")
create_tables()
logger.info("数据库表创建完成")

# 导入子路由
app.include_router(studentController.stu_router)
app.include_router(classController.class_router)
app.include_router(usersController.user_router)
app.include_router(teacherController.teacher_router)
app.include_router(courseController.course_router)
app.include_router(employmentController.employment_router)
app.include_router(scoreController.score_router)
app.include_router(classCourseController.class_course_router)


if __name__ == '__main__':
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8001, reload=True)
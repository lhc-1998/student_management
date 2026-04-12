from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware

from api import studentController, classController, usersController, teachercontroller, courseController, employmentController, scoreController
import model

from db.database import create_tables

app = FastAPI()

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",  # 前端开发服务器
        "http://localhost:8080",
        "https://yourdomain.com",  # 生产环境域名
    ],
    allow_credentials=True,  # 允许发送凭据（cookies、认证头部等）
    allow_methods=["*"],  # 允许所有HTTP方法
    # 或指定方法：allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"]
    allow_headers=["*"],  # 允许所有HTTP头部
    # 或指定头部：allow_headers=["Authorization", "Content-Type"]
)

# 创建数据库表
create_tables()

# 导入子路由
app.include_router(studentController.stu_router)
app.include_router(classController.class_router)
app.include_router(usersController.user_router)
app.include_router(teachercontroller.teacher_router)
app.include_router(courseController.course_router)
app.include_router(employmentController.employment_router)
app.include_router(scoreController.score_router)


if __name__ == '__main__':
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8001, reload=True)
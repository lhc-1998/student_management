from fastapi import FastAPI
from api import studentController, classController, usersController, teachercontroller, courseController, employmentController, scoreController
import model

from db.database import create_tables

app = FastAPI()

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
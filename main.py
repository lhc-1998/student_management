from fastapi import FastAPI
from api import studentController, classController
import model

from db.database import create_tables

app = FastAPI()

# 创建数据库表
create_tables()

# 导入子路由
app.include_router(studentController.stu_router, prefix="/students", tags=["学生模块"])
app.include_router(classController.class_router, prefix="/classes", tags=["班级模块"])


if __name__ == '__main__':
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8001, reload=True)
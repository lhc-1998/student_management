from fastapi import FastAPI
from api import studentController
import model
from config.database import create_tables

app = FastAPI()
# 创建数据库表
create_tables()
# 导入子路由
app.include_router(studentController.student_router, tags=["学生模块"])


if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
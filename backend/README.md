# 学生管理系统 - Backend

## 项目概述

基于 FastAPI + SQLAlchemy + MySQL 的学生管理系统后端服务，采用分层架构设计，集成了完善的日志系统。

## 项目结构

```
backend/
├── core/                     # 核心配置层
│   ├── logger.py            # 日志模块配置
│   └── __init__.py          # 模块导出
│
├── api/                      # Controller层（API层）
│   ├── studentController.py # 学生API
│   ├── classController.py   # 班级API
│   ├── teacherController.py # 教师API
│   ├── courseController.py  # 课程API
│   ├── scoreController.py   # 成绩API
│   ├── employmentController.py # 就业API
│   ├── classCourseController.py # 班级课程API
│   └── usersController.py  # 用户API
│
├── service/                  # Service层（业务逻辑层）
│   ├── studentService.py    # 学生业务逻辑
│   ├── classService.py      # 班级业务逻辑
│   └── teacherService.py    # 教师业务逻辑
│
├── dao/                      # DAO层（数据访问层）
│   ├── studentDao.py        # 学生数据访问
│   ├── classDao.py          # 班级数据访问
│   ├── teacherDao.py        # 教师数据访问
│   ├── courseDao.py         # 课程数据访问
│   ├── scoreDao.py          # 成绩数据访问
│   ├── employmentDao.py     # 就业数据访问
│   ├── classCourseDao.py    # 班级课程数据访问
│   └── usersDao.py          # 用户数据访问
│
├── model/                    # Model层（ORM模型）
│   ├── studentsInfo.py      # 学生模型
│   ├── teacherInfo.py       # 教师模型
│   ├── classInfo.py         # 班级模型
│   ├── courseInfo.py        # 课程模型
│   ├── scoreInfo.py         # 成绩模型
│   ├── employmentInfo.py    # 就业模型
│   ├── classToCourseInfo.py # 班级课程关联模型
│   └── baseInfo.py          # 基础模型
│
├── schema/                   # Schema层（数据验证）
│   ├── studentSchema.py     # 学生Schema
│   ├── teacherSchema.py     # 教师Schema
│   ├── classSchema.py       # 班级Schema
│   ├── courseSchema.py      # 课程Schema
│   ├── scoreSchema.py       # 成绩Schema
│   ├── employmentSchema.py  # 就业Schema
│   ├── classCourseSchema.py # 班级课程Schema（含Filter）
│   ├── userSchema.py        # 用户Schema
│   └── base_response.py     # 统一响应格式
│
├── db/                       # 数据库连接层
│   ├── database.py          # 数据库会话管理
│   └── __init__.py          # 模块导出
│
├── logs/                     # 日志目录（自动创建）
│   ├── app.log              # 应用日志（所有级别）
│   ├── api.log              # API层日志
│   ├── service.log           # Service层日志
│   ├── database.log          # 数据库日志
│   └── error.log            # 错误日志（ERROR及以上）
│
├── sql/                      # SQL脚本
│   ├── create_tables.sql    # 建表脚本
│   └── 测试数据.sql         # 测试数据
│
├── main.py                   # 应用入口
├── requirements.txt          # 依赖包
├── .env                     # 环境变量配置
├── .env.example             # 环境变量示例
├── .gitignore               # Git忽略配置
├── README.md                # 项目说明
└── SERVICE_LAYER_REFACTOR.md # 架构重构说明
```

## 架构设计

### 六层架构

```
┌─────────────────────────────────────────────────────────┐
│                   Controller层（API层）                   │
│  职责：接收HTTP请求、参数验证、调用Service、封装响应      │
│  文件：api/xxxController.py                              │
│  日志：记录请求参数、操作结果、业务异常                   │
└────────────────────────┬────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────┐
│                   Service层（业务逻辑层）                 │
│  职责：业务逻辑处理、参数验证、数据转换、关联数据处理      │
│  文件：service/xxxService.py                            │
│  日志：记录业务规则、验证结果、数据处理过程               │
└────────────────────────┬────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────┐
│                   DAO层（数据访问层）                    │
│  职责：纯数据库CRUD操作、SQL查询、ORM映射                │
│  文件：dao/xxxDao.py                                    │
│  特点：只做数据库操作，不包含业务逻辑                    │
└────────────────────────┬────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────┐
│                   DB层（数据库连接层）                    │
│  职责：数据库连接管理、会话管理                          │
│  文件：db/database.py                                    │
│  日志：记录连接状态、关键操作                            │
└────────────────────────┬────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────┐
│                   Core层（核心配置层）                    │
│  职责：日志配置和管理                                     │
│  文件：core/logger.py                                    │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│                   Model层（ORM模型层）                    │
│  职责：定义数据模型、表结构、字段关系                     │
│  文件：model/xxxInfo.py                                 │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│                   Schema层（数据验证层）                  │
│  职责：请求参数验证、响应数据转换                         │
│  文件：schema/xxxSchema.py                              │
└─────────────────────────────────────────────────────────┘
```

### 各层详细说明

#### 1. Controller层（API层）
**文件位置**：`api/`

**职责**：
- 接收和解析HTTP请求
- 调用Service层方法
- 封装统一响应格式（BaseResponse）
- 异常处理和错误响应
- 记录API访问日志

**特点**：
- 不包含业务逻辑
- 只负责路由和响应封装
- 使用 `@stu_router` 等装饰器定义路由
- 依赖注入获取数据库会话

**日志记录**：
- 记录请求参数（INFO）
- 记录操作结果（INFO）
- 记录业务异常（WARNING）
- 记录系统错误（ERROR）

#### 2. Service层（业务逻辑层）
**文件位置**：`service/`

**职责**：
- 业务逻辑处理和验证
- 参数完整性检查
- 数据转换和关联处理
- 组合多个DAO操作
- 业务规则判断

**特点**：
- 包含所有业务规则
- 参数验证（如班级是否存在、教师类型是否正确）
- 关联数据处理（如添加班级名称、教师姓名）
- 静态方法设计，无需实例化

**日志记录**：
- 记录业务处理过程（INFO）
- 记录参数验证失败（WARNING）
- 记录数据生成结果（INFO）

#### 3. DAO层（数据访问层）
**文件位置**：`dao/`

**职责**：
- 纯数据库CRUD操作
- SQL查询构建
- ORM映射
- 数据库会话操作

**特点**：
- 只做数据库操作
- 不包含业务逻辑
- 不做参数验证
- 不返回带有关联信息的数据

**日志记录**：
- 无业务日志
- 数据库连接日志由DB层记录

#### 4. DB层（数据库连接层）
**文件位置**：`db/`

**职责**：
- 数据库引擎创建
- 会话工厂管理
- 数据库连接池
- 表结构创建

**日志记录**：
- 记录数据库连接初始化（INFO）
- 记录表创建过程（INFO）

#### 5. Core层（核心配置层）
**文件位置**：`core/`

**职责**：
- 日志系统配置和管理
- 提供分层日志获取方法

**日志配置**：
- 控制台输出
- 文件输出（轮转）
- 分离错误日志
- 分层日志获取

#### 6. Model层（ORM模型层）
**文件位置**：`model/`

**职责**：
- 定义ORM模型
- 映射数据库表结构
- 定义字段类型和关系
- 基础字段定义（is_deleted等）

#### 7. Schema层（数据验证层）
**文件位置**：`schema/`

**职责**：
- 定义请求参数模型
- 定义响应数据模型
- 数据验证规则
- BaseResponse统一响应

### 数据流向示例

**查询学生列表**：
```
HTTP GET /students/
    ↓
Controller.read_students()
    - 记录日志：查询参数
    ↓
Service.get_students_list()
    - 调用DAO查询
    - 添加关联信息（班级名、教师名）
    - 记录日志：查询结果数量
    ↓
DAO.get_students()
    - 执行SQL查询
    - 返回原始数据
    ↓
DB Session
    - 数据库操作
    ↓
Model (StudentsInfo)
    - ORM映射
    ↓
DB (MySQL)
    ↓
返回结果
```

## 日志系统

### 日志模块
**文件位置**：`core/logger.py`

### 日志级别
- **DEBUG**: 详细调试信息
- **INFO**: 一般信息（默认级别）
- **WARNING**: 警告信息（参数验证失败等）
- **ERROR**: 错误信息（系统错误）
- **CRITICAL**: 严重错误

### 日志输出
1. **控制台输出**：实时显示所有日志
2. **文件输出**：`logs/app.log` - 所有级别日志
3. **错误日志**：`logs/error.log` - 仅ERROR及以上级别

### 日志轮转
- 单个文件最大10MB
- 保留5个历史备份
- 自动创建日志目录

### 分层日志获取
```python
from core import (
    get_logger,          # 通用logger
    get_api_logger,      # API层logger
    get_service_logger,  # Service层logger
    get_repository_logger, # DAO层logger
    get_db_logger,       # DB层logger
    get_app_logger       # 应用logger
)
```

### 日志使用示例

```python
from core import get_logger

logger = get_logger(__name__)

# 记录信息
logger.info("这是一条信息日志")

# 记录警告
logger.warning("这是一条警告日志")

# 记录错误
logger.error("这是一条错误日志")
```

## 快速开始

### 1. 安装依赖

```bash
cd backend
pip install -r requirements.txt
```

### 2. 配置数据库

复制 `.env.example` 为 `.env` 并修改数据库配置：

```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=project01
```

### 3. 初始化数据库

```bash
# 导入SQL脚本（如果需要）
mysql -u root -p project01 < sql/init.sql
```

### 4. 启动项目

```bash
# 直接运行
python main.py

# 或使用uvicorn
uvicorn main:app --host 0.0.0.0 --port 8001 --reload
```

### 5. 访问API文档

启动成功后，访问以下地址：

- Swagger文档: http://localhost:8001/docs
- ReDoc文档: http://localhost:8001/redoc
- API根路径: http://localhost:8001

### 6. 查看日志

日志文件位于 `logs/` 目录：

```bash
# 查看所有日志
type logs\app.log

# 只查看错误日志
type logs\error.log
```

## API端点

### 学生管理
- `GET /students/` - 获取学生列表
- `GET /students/{student_id}/` - 获取学生详情
- `POST /students/` - 创建学生
- `PUT /students/{student_id}/` - 更新学生
- `DELETE /students/{student_id}/` - 删除学生
- `POST /students/query/` - 多条件查询
- `GET /students/age-range/` - 按年龄范围查询
- `GET /students/stats/gender/` - 性别统计
- `GET /students/stats/class/` - 班级统计

### 班级管理
- `GET /classes/` - 获取班级列表
- `GET /classes/{class_id}` - 获取班级详情
- `POST /classes/` - 创建班级
- `PUT /classes/` - 更新班级
- `DELETE /classes/` - 删除班级
- `GET /classes/stats` - 班级统计

### 教师管理
- `GET /teachers/` - 获取教师列表
- `GET /teachers/{teacher_id}` - 获取教师详情
- `POST /teachers/` - 创建教师
- `PUT /teachers/` - 更新教师
- `DELETE /teachers/` - 删除教师
- `GET /teachers/student/{teacher_id}` - 获取教师带班信息

### 其他模块
- 课程管理: `/courses/`
- 成绩管理: `/scores/`
- 就业管理: `/employments/`
- 用户管理: `/users/`
- 班级课程: `/classCourses/`

## 统一响应格式

所有API接口使用 `BaseResponse` 统一返回格式：

```json
// 成功响应
{
    "code": 200,
    "message": "操作成功",
    "data": {...}
}

// 错误响应
{
    "code": 400,
    "message": "错误描述",
    "data": null
}
```

### 状态码说明
- **200**: 操作成功
- **400**: 参数错误（业务验证失败）
- **404**: 资源不存在
- **500**: 系统内部错误

## 技术栈

| 类别 | 技术 | 版本 |
|------|------|------|
| Web框架 | FastAPI | 0.104+ |
| ORM | SQLAlchemy | 2.0+ |
| 数据库 | MySQL | 5.7+ |
| 数据验证 | Pydantic | 2.0+ |
| 服务器 | Uvicorn | 0.24+ |
| 日志 | Python logging | 内置 |
| 数据库驱动 | PyMySQL | - |
| 环境变量 | python-dotenv | - |

## 环境变量

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| DB_HOST | 数据库主机 | localhost |
| DB_PORT | 数据库端口 | 3306 |
| DB_USER | 数据库用户名 | root |
| DB_PASSWORD | 数据库密码 | (空) |
| DB_NAME | 数据库名称 | project01 |

## 开发指南

### 添加新功能

1. **定义Model**: `model/xxxInfo.py`
   - 定义ORM模型
   - 映射数据库表结构

2. **定义Schema**: `schema/xxxSchema.py`
   - 定义请求Schema（Create、Update、Query）
   - 定义响应Schema（Response）

3. **创建DAO**: `dao/xxxDao.py`
   - 实现CRUD方法
   - 只做数据库操作

4. **创建Service**: `service/xxxService.py`
   - 实现业务逻辑
   - 参数验证
   - 关联数据处理
   - 添加日志记录

5. **创建Controller**: `api/xxxController.py`
   - 定义API路由
   - 调用Service方法（或DAO方法，如果无Service层）
   - 封装响应
   - 添加日志记录
   - 使用Pydantic Schema进行数据验证

6. **注册路由**: 在 `main.py` 中注册路由
   ```python
   app.include_router(xxxController.xxx_router)
   ```

7. **定义常量**: 在Controller文件顶部定义魔法数字
   ```python
   MAX_SALARY_LIMIT = 5  # 薪资排名显示数量
   ```

### 代码规范

1. **分层原则**：
   - Controller层不包含业务逻辑
   - Service层包含所有业务规则
   - DAO层只做数据库操作

2. **日志规范**：
   - API层：记录请求参数、操作结果
   - Service层：记录业务逻辑、验证结果
   - 使用合适的日志级别（INFO/WARNING/ERROR）

3. **异常处理**：
   - 业务异常抛出 `ValueError`（Controller层捕获为400）
   - 系统异常捕获 `Exception`（Controller层捕获为500）

4. **返回格式**：
   - 使用 `BaseResponse` 统一返回
   - 成功：`BaseResponse.success(data=...)`
   - 失败：`BaseResponse.error(code=..., message=...)`

5. **类型安全**：
   - API接口参数使用Pydantic Schema验证
   - 避免使用 `dict` 类型，使用明确的 Schema
   - 为所有参数添加类型注解

6. **代码规范**：
   - 文件名统一使用大驼峰（如 `studentController.py`）
   - 避免硬编码，使用常量定义（如 `TOP_SALARY_LIMIT = 5`）
   - 删除注释代码和无用代码
   - 删除临时脚本文件

7. **模块导出**：
   - `dao/__init__.py`: 导出所有DAO模块
   - `db/__init__.py`: 导出数据库配置
   - `schema/__init__.py`: 导出所有Schema模型

### 测试建议

```bash
# 运行测试（如果有）
pytest tests/

# 检查代码规范
flake8 backend/

# 类型检查
mypy backend/
```

## 部署

### 生产环境配置

1. **修改日志级别**：在生产环境可将日志级别设置为 WARNING
2. **配置数据库连接池**：根据负载调整连接池大小
3. **启用HTTPS**：配置SSL证书
4. **配置反向代理**：使用Nginx作为反向代理

### Docker部署

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["python", "main.py"]
```

### 使用Gunicorn部署

```bash
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8001
```

## 故障排查

### 常见问题

1. **数据库连接失败**
   - 检查 `.env` 配置
   - 确认数据库服务启动
   - 检查防火墙设置

2. **日志不输出**
   - 检查 `logs/` 目录权限
   - 确认日志配置正确

3. **API响应慢**
   - 检查数据库查询
   - 查看日志中的慢查询
   - 考虑添加索引

## 许可证

MIT License

## 联系方式

如有问题，请联系开发团队。

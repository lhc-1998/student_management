#!/usr/bin/env python
"""
综合测试脚本 - 测试所有代码功能
包括：依赖检查、数据库连接、API端点测试
"""
import sys
import subprocess
import time
from threading import Thread
import requests
import signal

# 测试配置
BASE_URL = "http://localhost:8001"
SERVER_PROCESS = None

def test_dependencies():
    """测试依赖是否安装"""
    print("=" * 60)
    print("1. Testing Dependencies")
    print("=" * 60)
    
    try:
        import fastapi
        import uvicorn
        import sqlalchemy
        import pymysql
        from dotenv import load_dotenv
        import pydantic
        import requests as req
        
        print("All dependencies installed:")
        print(f"  - FastAPI: {fastapi.__version__}")
        print(f"  - SQLAlchemy: {sqlalchemy.__version__}")
        print(f"  - Pydantic: {pydantic.__version__}")
        print(f"  - Requests: {req.__version__}")
        print("PASSED")
        return True
    except ImportError as e:
        print(f"FAILED: Missing dependency - {e}")
        return False

def test_database():
    """测试数据库连接"""
    print("\n" + "=" * 60)
    print("2. Testing Database Connection")
    print("=" * 60)
    
    try:
        from db.database import engine, Base
        from core import get_db_logger
        
        logger = get_db_logger()
        
        # 测试连接
        connection = engine.connect()
        connection.close()
        
        # 尝试创建表
        Base.metadata.create_all(bind=engine)
        
        print("Database connection: OK")
        print("Database tables: Created/Verified")
        print("PASSED")
        return True
    except Exception as e:
        print(f"FAILED: {str(e)}")
        return False

def start_server():
    """启动FastAPI服务器"""
    global SERVER_PROCESS
    print("\n" + "=" * 60)
    print("3. Starting FastAPI Server")
    print("=" * 60)
    
    try:
        # 启动服务器（在子进程中）
        SERVER_PROCESS = subprocess.Popen(
            [sys.executable, "main.py"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        # 等待服务器启动
        print("Waiting for server to start...")
        time.sleep(8)  # 增加等待时间
        
        # 检查服务器是否运行
        try:
            response = requests.get(f"{BASE_URL}/", timeout=2)
            print(f"Server started successfully at {BASE_URL}")
            print("PASSED")
            return True
        except requests.exceptions.ConnectionError:
            print("FAILED: Server did not start")
            return False
            
    except Exception as e:
        print(f"FAILED: {str(e)}")
        return False

def test_api_endpoints():
    """测试所有API端点"""
    print("\n" + "=" * 60)
    print("4. Testing API Endpoints")
    print("=" * 60)
    
    endpoints = [
        ("GET", "/", "Root endpoint"),
        ("GET", "/students/", "Student list"),
        ("GET", "/classes/", "Class list"),
        ("GET", "/teachers/", "Teacher list"),
        ("GET", "/courses/", "Course list"),
        ("GET", "/scores/", "Score list"),
        ("GET", "/users/", "User list"),
        ("GET", "/employments/", "Employment list"),
        ("GET", "/class-courses/", "Class-Course list"),
    ]
    
    passed = 0
    failed = 0
    
    for method, path, description in endpoints:
        url = f"{BASE_URL}{path}"
        try:
            if method == "GET":
                response = requests.get(url, timeout=5)
            
            status_icon = "OK" if response.status_code == 200 else "FAIL"
            print(f"[{status_icon}] {method:6} {path:20} - {response.status_code:3} - {description}")
            
            if response.status_code == 200:
                passed += 1
            else:
                failed += 1
                
        except Exception as e:
            print(f"[FAIL] {method:6} {path:20} - ERR  - {description}")
            print(f"   Error: {str(e)}")
            failed += 1
    
    print(f"\nResults: {passed} passed, {failed} failed")
    print("PASSED" if failed == 0 else "FAILED")
    return failed == 0

def test_code_structure():
    """测试代码结构"""
    print("\n" + "=" * 60)
    print("5. Testing Code Structure")
    print("=" * 60)
    
    issues = []
    
    # 检查Service层是否存在
    service_modules = [
        "studentService",
        "classService",
        "teacherService",
        "userService",
        "courseService",
        "employmentService",
        "scoreService",
        "classCourseService"
    ]
    
    print("\nChecking Service Layer:")
    for module in service_modules:
        try:
            __import__(f"service.{module}")
            print(f"  [OK] {module}.py")
        except ImportError:
            print(f"  [FAIL] {module}.py - NOT FOUND")
            issues.append(f"Missing {module}.py")
    
    # 检查Controller层是否存在
    controller_modules = [
        "studentController",
        "classController",
        "teacherController",
        "usersController",
        "courseController",
        "employmentController",
        "scoreController",
        "classCourseController"
    ]
    
    print("\nChecking Controller Layer:")
    for module in controller_modules:
        try:
            __import__(f"api.{module}")
            print(f"  [OK] {module}.py")
        except ImportError:
            print(f"  [FAIL] {module}.py - NOT FOUND")
            issues.append(f"Missing {module}.py")
    
    # 检查DAO层是否存在
    dao_modules = [
        "studentDao",
        "classDao",
        "teacherDao",
        "usersDao",
        "courseDao",
        "employmentDao",
        "scoreDao",
        "classCourseDao"
    ]
    
    print("\nChecking DAO Layer:")
    for module in dao_modules:
        try:
            __import__(f"dao.{module}")
            print(f"  [OK] {module}.py")
        except ImportError:
            print(f"  [FAIL] {module}.py - NOT FOUND")
            issues.append(f"Missing {module}.py")
    
    # 检查Schema层是否存在
    schema_modules = [
        "studentSchema",
        "classSchema",
        "teacherSchema",
        "userSchema",
        "courseSchema",
        "employmentSchema",
        "scoreSchema",
        "classCourseSchema"
    ]
    
    print("\nChecking Schema Layer:")
    for module in schema_modules:
        try:
            __import__(f"schema.{module}")
            print(f"  [OK] {module}.py")
        except ImportError:
            print(f"  [FAIL] {module}.py - NOT FOUND")
            issues.append(f"Missing {module}.py")
    
    # 检查Model层是否存在
    model_modules = [
        "studentsInfo",
        "classInfo",
        "teacherInfo",
        "userInfo",
        "courseInfo",
        "employmentInfo",
        "scoreInfo",
        "classToCourseInfo"
    ]
    
    print("\nChecking Model Layer:")
    for module in model_modules:
        try:
            __import__(f"model.{module}")
            print(f"  [OK] {module}.py")
        except ImportError:
            print(f"  [FAIL] {module}.py - NOT FOUND")
            issues.append(f"Missing {module}.py")
    
    if not issues:
        print("\nPASSED: All modules present")
        return True
    else:
        print(f"\nFAILED: {len(issues)} issues found")
        for issue in issues:
            print(f"  - {issue}")
        return False

def stop_server():
    """停止服务器"""
    global SERVER_PROCESS
    if SERVER_PROCESS:
        print("\nStopping server...")
        try:
            SERVER_PROCESS.terminate()
            SERVER_PROCESS.wait(timeout=5)
            print("Server stopped successfully")
        except:
            try:
                SERVER_PROCESS.kill()
                print("Server force killed")
            except:
                pass

def main():
    """主测试函数"""
    print("\n" + "=" * 60)
    print(" STUDENT MANAGEMENT SYSTEM - COMPREHENSIVE TEST")
    print("=" * 60)
    
    results = []
    
    # 1. 测试依赖
    results.append(("Dependencies", test_dependencies()))
    
    # 2. 测试数据库
    results.append(("Database", test_database()))
    
    # 3. 启动服务器
    results.append(("Server Startup", start_server()))
    
    if results[-1][1]:  # 服务器启动成功才继续
        try:
            # 4. 测试API端点
            results.append(("API Endpoints", test_api_endpoints()))
            
            # 5. 测试代码结构
            results.append(("Code Structure", test_code_structure()))
            
        finally:
            # 停止服务器
            stop_server()
    else:
        print("\nSkipping API tests (server not started)")
        results.append(("API Endpoints", False))
        results.append(("Code Structure", test_code_structure()))
    
    # 打印测试结果摘要
    print("\n" + "=" * 60)
    print(" TEST SUMMARY")
    print("=" * 60)
    
    for test_name, passed in results:
        status = "PASSED" if passed else "FAILED"
        print(f"  {test_name:20} {status}")
    
    total_passed = sum(1 for _, passed in results if passed)
    total_tests = len(results)
    
    print("\n" + "=" * 60)
    print(f" TOTAL: {total_passed}/{total_tests} tests passed")
    print("=" * 60)
    
    # 返回退出码
    sys.exit(0 if total_passed == total_tests else 1)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        stop_server()
        sys.exit(1)

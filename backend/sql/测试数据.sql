-- 1. 教师信息表 (teacher_info)
-- role: 1-授课老师/2-班主任/3-顾问
INSERT INTO `teacher_info` (`teacher_id`, `name`, `phone`, `email`, `role`, `is_deleted`, `create_time`, `update_time`) VALUES
('T001', '张三', '13800138001', 'zhangsan@example.com', 1, 0, NOW(), NOW()),
('T002', '李四', '13800138002', 'lisi@example.com', 2, 0, NOW(), NOW()),
('T003', '王五', '13800138003', 'wangwu@example.com', 3, 0, NOW(), NOW()),
('T004', '赵六', '13800138004', 'zhaoliu@example.com', 1, 0, NOW(), NOW()),
('T005', '孙七', '13800138005', 'sunqi@example.com', 2, 0, NOW(), NOW());

-- 2. 课程信息表 (course_info)
INSERT INTO `course_info` (`course_id`, `course_name`, `is_deleted`, `create_time`, `update_time`) VALUES
('C001', 'Python基础', 0, NOW(), NOW()),
('C002', 'FastAPI Web开发', 0, NOW(), NOW()),
('C003', 'MySQL数据库', 0, NOW(), NOW()),
('C004', '数据分析实战', 0, NOW(), NOW()),
('C005', '机器学习入门', 0, NOW(), NOW());

-- 3. 班级信息表 (class_info)
INSERT INTO `class_info` (`class_id`, `teacher_id`, `class_name`, `start_date`, `is_deleted`, `create_time`, `update_time`) VALUES
('CLS001', 'T002', 'Python全栈1班', '2026-01-01', 0, NOW(), NOW()),
('CLS002', 'T005', '数据科学2班', '2026-02-15', 0, NOW(), NOW());

-- 4. 学生信息表 (student_info)
INSERT INTO `student_info` (`student_id`, `class_id`, `advisor_id`, `name`, `age`, `gender`, `hometown`, `school`, `major`, `enrollment_date`, `graduation_date`, `education`, `is_deleted`, `create_time`, `update_time`) VALUES
('S001', 'CLS001', 'T003', '小明', 22, '男', '北京', '清华大学', '计算机科学', '2026-01-01', '2026-07-01', '本科', 0, NOW(), NOW()),
('S002', 'CLS001', 'T003', '小红', 21, '女', '上海', '复旦大学', '软件工程', '2026-01-01', '2026-07-01', '本科', 0, NOW(), NOW()),
('S003', 'CLS002', 'T003', '小华', 23, '男', '广州', '中山大学', '数学', '2026-02-15', '2026-08-15', '硕士', 0, NOW(), NOW()),
('S004', 'CLS002', 'T003', '小芳', 22, '女', '深圳', '深圳大学', '自动化', '2026-02-15', '2026-08-15', '本科', 0, NOW(), NOW());

-- 5. 学生成绩表 (grade_report)
INSERT INTO `grade_report` (`student_id`, `course_id`, `exam_sequence`, `score`, `is_deleted`, `create_time`, `update_time`) VALUES
('S001', 'C001', '期末考试', 95.50, 0, NOW(), NOW()),
('S001', 'C002', '期末考试', 88.00, 0, NOW(), NOW()),
('S002', 'C001', '期末考试', 92.00, 0, NOW(), NOW()),
('S003', 'C003', '期中测试', 85.50, 0, NOW(), NOW()),
('S004', 'C004', '随堂测验', 78.00, 0, NOW(), NOW());

-- 6. 学生就业信息表 (employment_info)
INSERT INTO `employment_info` (`student_id`, `employment_open_date`, `offer_date`, `company_name`, `salary`, `is_deleted`, `create_time`, `update_time`) VALUES
('S001', '2026-06-01 09:00:00', '2026-06-15 14:00:00', '字节跳动', 25000, 0, NOW(), NOW()),
('S002', '2026-06-01 09:00:00', '2026-06-20 10:00:00', '腾讯', 22000, 0, NOW(), NOW());

-- 7. 班级-课程 关联表 (class_course)
INSERT INTO `class_course` (`class_id`, `course_id`, `teacher_id`, `start_time`, `end_time`, `is_deleted`, `create_time`, `update_time`) VALUES
('CLS001', 'C001', 'T001', '2026-01-01 09:00:00', '2026-02-01 17:00:00', 0, NOW(), NOW()),
('CLS001', 'C002', 'T004', '2026-02-02 09:00:00', '2026-03-01 17:00:00', 0, NOW(), NOW()),
('CLS002', 'C003', 'T001', '2026-02-15 09:00:00', '2026-03-15 17:00:00', 0, NOW(), NOW());

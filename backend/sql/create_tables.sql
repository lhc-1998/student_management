CREATE TABLE `class_course` (
  `id` int NOT NULL AUTO_INCREMENT COMMENT '自增主键',
  `class_id` varchar(50) COLLATE utf8mb4_general_ci NOT NULL COMMENT '班级ID',
  `course_id` varchar(50) COLLATE utf8mb4_general_ci NOT NULL COMMENT '课程ID',
  `teacher_id` varchar(50) COLLATE utf8mb4_general_ci NOT NULL COMMENT '授课老师ID',
  `start_time` datetime DEFAULT NULL COMMENT '课程开始时间',
  `end_time` datetime DEFAULT NULL COMMENT '课程结束时间',
  `is_deleted` smallint NOT NULL DEFAULT '0' COMMENT '逻辑删除，0-未删 1-已删',
  `create_time` datetime NOT NULL DEFAULT (now()) COMMENT '创建时间',
  `update_time` datetime NOT NULL DEFAULT (now()) COMMENT '更新时间',
  PRIMARY KEY (`id`),
  KEY `ix_class_course_id` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;


CREATE TABLE `class_info` (
  `id` int NOT NULL AUTO_INCREMENT COMMENT '自增主键',
  `class_id` varchar(50) COLLATE utf8mb4_general_ci NOT NULL COMMENT '班级ID',
  `teacher_id` varchar(50) COLLATE utf8mb4_general_ci NOT NULL COMMENT '班主任ID',
  `class_name` varchar(50) COLLATE utf8mb4_general_ci NOT NULL COMMENT '班级名称',
  `start_date` date DEFAULT NULL COMMENT '开班时间',
  `is_deleted` smallint NOT NULL DEFAULT '0' COMMENT '逻辑删除，0-未删 1-已删',
  `create_time` datetime NOT NULL DEFAULT (now()) COMMENT '创建时间',
  `update_time` datetime NOT NULL DEFAULT (now()) COMMENT '更新时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `class_id` (`class_id`),
  KEY `ix_class_info_id` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;



CREATE TABLE `course_info` (
  `id` int NOT NULL AUTO_INCREMENT COMMENT '自增主键',
  `course_id` varchar(50) COLLATE utf8mb4_general_ci NOT NULL COMMENT '课程id',
  `course_name` varchar(50) COLLATE utf8mb4_general_ci NOT NULL COMMENT '课程名称',
  `is_deleted` smallint NOT NULL DEFAULT '0' COMMENT '逻辑删除，0-未删 1-已删',
  `create_time` datetime NOT NULL DEFAULT (now()) COMMENT '创建时间',
  `update_time` datetime NOT NULL DEFAULT (now()) COMMENT '更新时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `course_id` (`course_id`),
  KEY `ix_course_info_id` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;


CREATE TABLE `employment_info` (
  `id` int NOT NULL AUTO_INCREMENT COMMENT '自增主键',
  `student_id` varchar(50) COLLATE utf8mb4_general_ci NOT NULL COMMENT '学生ID',
  `employment_open_date` datetime DEFAULT NULL COMMENT '简历开放时间',
  `offer_date` datetime DEFAULT NULL COMMENT 'Offer下发时间',
  `company_name` varchar(100) COLLATE utf8mb4_general_ci DEFAULT NULL COMMENT '就业公司',
  `salary` int DEFAULT NULL COMMENT '薪资',
  `is_deleted` smallint NOT NULL DEFAULT '0' COMMENT '逻辑删除，0-未删 1-已删',
  `create_time` datetime NOT NULL DEFAULT (now()) COMMENT '创建时间',
  `update_time` datetime NOT NULL DEFAULT (now()) COMMENT '更新时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `student_id` (`student_id`),
  KEY `ix_employment_info_id` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;


CREATE TABLE `grade_report` (
  `id` int NOT NULL AUTO_INCREMENT COMMENT '自增主键',
  `student_id` varchar(50) COLLATE utf8mb4_general_ci NOT NULL COMMENT '学生ID',
  `course_id` varchar(50) COLLATE utf8mb4_general_ci NOT NULL COMMENT '课程ID',
  `exam_sequence` varchar(20) COLLATE utf8mb4_general_ci DEFAULT NULL COMMENT '考核序次',
  `score` decimal(5,2) DEFAULT NULL COMMENT '成绩',
  `is_deleted` smallint NOT NULL DEFAULT '0' COMMENT '逻辑删除，0-未删 1-已删',
  `create_time` datetime NOT NULL DEFAULT (now()) COMMENT '创建时间',
  `update_time` datetime NOT NULL DEFAULT (now()) COMMENT '更新时间',
  PRIMARY KEY (`id`),
  KEY `ix_grade_report_id` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;


CREATE TABLE `student_info` (
  `id` int NOT NULL AUTO_INCREMENT COMMENT '自增主键',
  `student_id` varchar(50) COLLATE utf8mb4_general_ci NOT NULL COMMENT '学生ID',
  `class_id` varchar(50) COLLATE utf8mb4_general_ci NOT NULL COMMENT '所属班级ID',
  `advisor_id` varchar(50) COLLATE utf8mb4_general_ci DEFAULT NULL COMMENT '顾问老师ID',
  `name` varchar(50) COLLATE utf8mb4_general_ci NOT NULL COMMENT '学生姓名',
  `age` int DEFAULT NULL COMMENT '年龄',
  `gender` varchar(10) COLLATE utf8mb4_general_ci DEFAULT NULL COMMENT '性别',
  `hometown` varchar(100) COLLATE utf8mb4_general_ci DEFAULT NULL COMMENT '籍贯',
  `school` varchar(100) COLLATE utf8mb4_general_ci DEFAULT NULL COMMENT '毕业院校',
  `major` varchar(50) COLLATE utf8mb4_general_ci DEFAULT NULL COMMENT '专业',
  `enrollment_date` date DEFAULT NULL COMMENT '入学时间',
  `graduation_date` date DEFAULT NULL COMMENT '毕业时间',
  `education` varchar(20) COLLATE utf8mb4_general_ci DEFAULT NULL COMMENT '学历',
  `is_deleted` smallint NOT NULL DEFAULT '0' COMMENT '逻辑删除，0-未删 1-已删',
  `create_time` datetime NOT NULL DEFAULT (now()) COMMENT '创建时间',
  `update_time` datetime NOT NULL DEFAULT (now()) COMMENT '更新时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `student_id` (`student_id`),
  KEY `ix_student_info_id` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;


CREATE TABLE `teacher_info` (
  `id` int NOT NULL AUTO_INCREMENT COMMENT '自增主键',
  `teacher_id` varchar(50) COLLATE utf8mb4_general_ci NOT NULL COMMENT '老师ID',
  `name` varchar(50) COLLATE utf8mb4_general_ci NOT NULL COMMENT '老师姓名',
  `phone` varchar(20) COLLATE utf8mb4_general_ci DEFAULT NULL COMMENT '联系电话',
  `email` varchar(50) COLLATE utf8mb4_general_ci DEFAULT NULL COMMENT '邮箱',
  `role` int NOT NULL COMMENT '身份：1-授课老师/2-班主任/3-顾问',
  `is_deleted` smallint NOT NULL DEFAULT '0' COMMENT '逻辑删除，0-未删 1-已删',
  `create_time` datetime NOT NULL DEFAULT (now()) COMMENT '创建时间',
  `update_time` datetime NOT NULL DEFAULT (now()) COMMENT '更新时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `teacher_id` (`teacher_id`),
  KEY `ix_teacher_info_id` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
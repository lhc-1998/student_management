import service from './axios'

// 获取成绩列表
export const getScores = (params) => {
  return service({
    url: '/scores/',
    method: 'get',
    params
  })
}

// 获取成绩详情
export const getScoreById = (id) => {
  return service({
    url: `/scores/${id}`,
    method: 'get'
  })
}

// 获取学生成绩
export const getStudentScores = (studentId) => {
  return service({
    url: `/scores/student/${studentId}`,
    method: 'get'
  })
}

// 创建成绩
export const createScore = (data) => {
  return service({
    url: '/scores/',
    method: 'post',
    data
  })
}

// 更新成绩
export const updateScore = (id, data) => {
  return service({
    url: `/scores/${id}`,
    method: 'put',
    data
  })
}

// 删除成绩
export const deleteScore = (id) => {
  return service({
    url: `/scores/${id}`,
    method: 'delete'
  })
}

// 获取成绩统计信息
export const getScoreStats = () => {
  return service({
    url: '/scores/stats',
    method: 'get'
  })
}

// 获取80分以上的学生
export const getScoresAbove80 = () => {
  return service({
    url: '/scores/above-80',
    method: 'get'
  })
}

// 获取两次以上不及格的学生
export const getScoresBelow60 = () => {
  return service({
    url: '/scores/below-60',
    method: 'get'
  })
}

// 获取班级平均分
export const getClassAverageScores = () => {
  return service({
    url: '/scores/class-average-all',
    method: 'get'
  })
}

// 获取班级某次考试的平均分
export const getClassAverageScore = (class_id, exam_sequence) => {
  return service({
    url: '/scores/class/average',
    method: 'get',
    params: { class_id, exam_sequence }
  })
}

// 获取学生的考试次数，并根据分数筛选
export const getStudentExamCount = (student_id, min_score, max_score) => {
  return service({
    url: '/scores/student/exams',
    method: 'get',
    params: { student_id, min_score, max_score }
  })
}

// 获取所有考试成绩均达到指定分数阈值以上的学生
export const getStudentsAboveThreshold = (threshold) => {
  return service({
    url: '/scores/students/above-threshold',
    method: 'get',
    params: { threshold }
  })
}
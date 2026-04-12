import service from './axios'

// 获取学生列表
export const getStudents = (params) => {
  return service({
    url: '/students',
    method: 'get',
    params
  })
}

// 获取学生详情
export const getStudentById = (studentId) => {
  return service({
    url: `/students/${studentId}`,
    method: 'get'
  })
}

// 创建学生
export const createStudent = (data) => {
  return service({
    url: '/students',
    method: 'post',
    data
  })
}

// 更新学生信息
export const updateStudent = (studentId, data) => {
  return service({
    url: `/students/${studentId}`,
    method: 'put',
    data
  })
}

// 删除学生
export const deleteStudent = (studentId) => {
  return service({
    url: `/students/${studentId}`,
    method: 'delete'
  })
}

// 多条件查询学生
export const queryStudents = (data) => {
  return service({
    url: '/students/query',
    method: 'post',
    data
  })
}

// 获取超过30岁的学员
export const getStudentsOver30 = () => {
  return service({
    url: '/students/over-30',
    method: 'get'
  })
}

// 获取学生年龄分布
export const getStudentAgeStats = () => {
  return service({
    url: '/students/stats/age',
    method: 'get'
  })
}

// 获取学生性别分布
export const getStudentGenderStats = () => {
  return service({
    url: '/students/stats/gender',
    method: 'get'
  })
}
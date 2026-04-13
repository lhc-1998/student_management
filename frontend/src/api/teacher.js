import service from './axios'

// 获取教师列表
export const getTeachers = (params) => {
  return service({
    url: '/teachers/',
    method: 'get',
    params
  })
}

// 获取教师详情
export const getTeacherById = (id) => {
  return service({
    url: `/teachers/${id}/`,
    method: 'get'
  })
}

// 创建教师
export const createTeacher = (data) => {
  return service({
    url: '/teachers/',
    method: 'post',
    data
  })
}

// 更新教师信息
export const updateTeacher = (id, data) => {
  return service({
    url: `/teachers/${id}/`,
    method: 'put',
    data
  })
}

// 删除教师
export const deleteTeacher = (id) => {
  return service({
    url: `/teachers/${id}/`,
    method: 'delete'
  })
}
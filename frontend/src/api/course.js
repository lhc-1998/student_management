import service from './axios'

// 获取课程列表
export const getCourses = (params) => {
  return service({
    url: '/courses',
    method: 'get',
    params
  })
}

// 获取课程详情
export const getCourseById = (id) => {
  return service({
    url: `/courses/${id}`,
    method: 'get'
  })
}

// 创建课程
export const createCourse = (data) => {
  return service({
    url: '/courses',
    method: 'post',
    data
  })
}

// 更新课程信息
export const updateCourse = (id, data) => {
  return service({
    url: `/courses/${id}`,
    method: 'put',
    data
  })
}

// 删除课程
export const deleteCourse = (id) => {
  return service({
    url: `/courses/${id}`,
    method: 'delete'
  })
}
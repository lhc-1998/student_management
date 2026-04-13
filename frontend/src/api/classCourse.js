import service from './axios'

// 获取班级课程关联列表
export const getClassCourses = (params) => {
  return service({
    url: '/class-courses/',
    method: 'get',
    params
  })
}

// 获取班级课程关联详情
export const getClassCourseById = (id) => {
  return service({
    url: `/class-courses/${id}/`,
    method: 'get'
  })
}

// 通过班级ID获取课程关联
export const getClassCoursesByClassId = (classId) => {
  return service({
    url: `/class-courses/class/${classId}/`,
    method: 'get'
  })
}

// 通过课程ID获取班级关联
export const getClassCoursesByCourseId = (courseId) => {
  return service({
    url: `/class-courses/course/${courseId}/`,
    method: 'get'
  })
}

// 创建班级课程关联
export const createClassCourse = (data) => {
  return service({
    url: '/class-courses/',
    method: 'post',
    data
  })
}

// 更新班级课程关联
export const updateClassCourse = (id, data) => {
  return service({
    url: `/class-courses/${id}/`,
    method: 'put',
    data
  })
}

// 删除班级课程关联
export const deleteClassCourse = (id) => {
  return service({
    url: `/class-courses/${id}/`,
    method: 'delete'
  })
}

// 批量创建班级课程关联
export const batchCreateClassCourses = (classCourses) => {
  return service({
    url: '/class-courses/batch/create/',
    method: 'post',
    data: classCourses
  })
}

// 批量更新班级课程关联
export const batchUpdateClassCourses = (classCourses) => {
  return service({
    url: '/class-courses/batch/update/',
    method: 'put',
    data: classCourses
  })
}

// 批量删除班级课程关联
export const batchDeleteClassCourses = (ids) => {
  return service({
    url: '/class-courses/batch/delete/',
    method: 'delete',
    data: ids
  })
}

// 按条件筛选班级课程关联
export const filterClassCourses = (filters) => {
  return service({
    url: '/class-courses/filter/',
    method: 'post',
    data: filters
  })
}

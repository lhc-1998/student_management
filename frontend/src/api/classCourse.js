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
export const getClassCourseById = (classId, courseId) => {
  return service({
    url: `/class-courses/${classId}/${courseId}/`,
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
export const updateClassCourse = (classId, courseId, data) => {
  return service({
    url: `/class-courses/${classId}/${courseId}/`,
    method: 'put',
    data
  })
}

// 删除班级课程关联
export const deleteClassCourse = (classId, courseId) => {
  return service({
    url: `/class-courses/${classId}/${courseId}/`,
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
export const batchDeleteClassCourses = (classCoursePairs) => {
  return service({
    url: '/class-courses/batch/delete/',
    method: 'delete',
    data: classCoursePairs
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

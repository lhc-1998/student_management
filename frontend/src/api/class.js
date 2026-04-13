import service from './axios'

// 获取班级列表
export const getClasses = (params) => {
  return service({
    url: '/classes/',
    method: 'get',
    params
  })
}

// 获取班级详情
export const getClassById = (classId) => {
  return service({
    url: `/classes/${classId}/`,
    method: 'get'
  })
}

// 创建班级
export const createClass = (data) => {
  return service({
    url: '/classes/',
    method: 'post',
    data
  })
}

// 更新班级信息
export const updateClass = (classId, data) => {
  return service({
    url: `/classes/${classId}/`,
    method: 'put',
    data
  })
}

// 删除班级
export const deleteClass = (classId) => {
  return service({
    url: `/classes/${classId}/`,
    method: 'delete'
  })
}

// 获取班级统计信息
export const getClassStats = () => {
  return service({
    url: '/classes/stats/',
    method: 'get'
  })
}
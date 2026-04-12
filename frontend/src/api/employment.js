import service from './axios'

// 获取就业信息列表
export const getEmploymentList = (params) => {
  return service({
    url: '/employments',
    method: 'get',
    params
  })
}

// 获取就业信息详情
export const getEmploymentById = (id) => {
  return service({
    url: `/employments/${id}`,
    method: 'get'
  })
}

// 创建就业信息
export const createEmployment = (data) => {
  return service({
    url: '/employments',
    method: 'post',
    data
  })
}

// 更新就业信息
export const updateEmployment = (id, data) => {
  return service({
    url: `/employments/${id}`,
    method: 'put',
    data
  })
}

// 删除就业信息
export const deleteEmployment = (id) => {
  return service({
    url: `/employments/${id}`,
    method: 'delete'
  })
}

// 获取薪资排名
export const getSalaryStats = () => {
  return service({
    url: '/employments/stats/salary',
    method: 'get'
  })
}

// 获取就业时长统计
export const getEmploymentDurationStats = () => {
  return service({
    url: '/employments/stats/duration',
    method: 'get'
  })
}

// 获取班级平均就业时长
export const getClassEmploymentDurationStats = () => {
  return service({
    url: '/employments/stats/class-duration',
    method: 'get'
  })
}
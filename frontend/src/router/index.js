import { createRouter, createWebHistory } from 'vue-router'
import Layout from '../components/Layout.vue'

const routes = [
  {
    path: '/',
    component: Layout,
    redirect: '/dashboard',
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('../views/dashboard/index.vue'),
        meta: {
          title: '仪表盘'
        }
      },
      {
        path: 'students',
        name: 'Students',
        component: () => import('../views/student/index.vue'),
        meta: {
          title: '学生管理'
        }
      },
      {
        path: 'students/detail/:id',
        name: 'StudentDetail',
        component: () => import('../views/student/detail.vue'),
        meta: {
          title: '学生详情'
        }
      },
      {
        path: 'classes',
        name: 'Classes',
        component: () => import('../views/class/index.vue'),
        meta: {
          title: '班级管理'
        }
      },
      {
        path: 'classes/detail/:id',
        name: 'ClassDetail',
        component: () => import('../views/class/detail.vue'),
        meta: {
          title: '班级详情'
        }
      },
      {
        path: 'classes/teachers',
        name: 'ClassTeachers',
        component: () => import('../views/class/teachers.vue'),
        meta: {
          title: '班级授课教师管理'
        }
      },
      {
        path: 'scores',
        name: 'Scores',
        component: () => import('../views/score/index.vue'),
        meta: {
          title: '成绩管理'
        }
      },
      {
        path: 'courses',
        name: 'Courses',
        component: () => import('../views/course/index.vue'),
        meta: {
          title: '课程管理'
        }
      },
      {
        path: 'employment',
        name: 'Employment',
        component: () => import('../views/employment/index.vue'),
        meta: {
          title: '就业管理'
        }
      },
      {
        path: 'teachers',
        name: 'Teachers',
        component: () => import('../views/teacher/index.vue'),
        meta: {
          title: '老师管理'
        }
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
<template>
  <div class="layout">
    <el-container>
      <el-aside width="200px">
        <div class="logo">
          <h2>学生管理系统</h2>
        </div>
        <el-menu
          :default-active="activePath"
          class="el-menu-vertical-demo"
          @select="handleMenuSelect"
        >
          <el-menu-item index="/dashboard">
            <el-icon><HomeFilled /></el-icon>
            <span>仪表盘</span>
          </el-menu-item>
          <el-menu-item index="/students">
            <el-icon><User /></el-icon>
            <span>学生管理</span>
          </el-menu-item>
          <el-menu-item index="/classes">
            <el-icon><Collection /></el-icon>
            <span>班级管理</span>
          </el-menu-item>
          <el-menu-item index="/classes/teachers">
            <el-icon><UserFilled /></el-icon>
            <span>授课教师管理</span>
          </el-menu-item>
          <el-menu-item index="/scores">
            <el-icon><DataAnalysis /></el-icon>
            <span>成绩管理</span>
          </el-menu-item>
          <el-menu-item index="/courses">
            <el-icon><Reading /></el-icon>
            <span>课程管理</span>
          </el-menu-item>
          <el-menu-item index="/employment">
            <el-icon><Briefcase /></el-icon>
            <span>就业管理</span>
          </el-menu-item>
          <el-menu-item index="/teachers">
            <el-icon><Avatar /></el-icon>
            <span>老师管理</span>
          </el-menu-item>
        </el-menu>
      </el-aside>
      <el-container is-vertical>
        <el-header>
          <div class="header-title">{{ currentTitle }}</div>
        </el-header>
        <el-main>
          <router-view v-slot="{ Component }">
            <transition name="fade" mode="out-in">
              <component :is="Component" />
            </transition>
          </router-view>
        </el-main>
      </el-container>
    </el-container>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { HomeFilled, User, Collection, DataAnalysis, Reading, Briefcase, Avatar, UserFilled } from '@element-plus/icons-vue'

const route = useRoute()
const router = useRouter()

const activePath = computed(() => route.path)

const currentTitle = computed(() => {
  const routeMeta = route.meta
  return routeMeta.title || '学生管理系统'
})

const handleMenuSelect = (key) => {
  router.push(key)
}

watch(
  () => route.path,
  (newPath) => {
    // 可以在这里添加页面切换的逻辑
  }
)
</script>

<style scoped>
.layout {
  height: 100vh;
  width: 100%;
  display: flex;
}

.logo {
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  background-color: #409EFF;
  margin-bottom: 20px;
}

.logo h2 {
  margin: 0;
  font-size: 18px;
}

.el-aside {
  background-color: #303133;
  color: #fff;
  height: 100vh;
  position: fixed;
  left: 0;
  top: 0;
  z-index: 10;
}

.el-menu-vertical-demo {
  background-color: #303133;
  border-right: none;
}

.el-menu-item {
  color: #fff;
}

.el-menu-item:hover {
  background-color: #409EFF !important;
}

.el-menu-item.is-active {
  background-color: #409EFF !important;
}

.el-container {
  flex: 1;
  margin-left: 200px;
  height: 100vh;
  display: flex;
  flex-direction: row;
}

.el-container.is-vertical {
  display: flex;
  flex-direction: column;
  flex: 1;
}

.el-header {
  background-color: #f5f7fa;
  padding: 0 20px;
  display: flex;
  align-items: center;
  border-bottom: 1px solid #e4e7ed;
  flex-shrink: 0;
}

.header-title {
  font-size: 18px;
  font-weight: bold;
  color: #303133;
}

.el-main {
  padding: 20px;
  background-color: #f5f7fa;
  overflow-y: auto;
  flex: 1;
  min-height: 0;
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
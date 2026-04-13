<template>
  <div class="dashboard">
    <el-row :gutter="20">
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-content">
            <div class="stat-number">{{ studentCount }}</div>
            <div class="stat-label">学生总数</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-content">
            <div class="stat-number">{{ classCount }}</div>
            <div class="stat-label">班级总数</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-content">
            <div class="stat-number">{{ courseCount }}</div>
            <div class="stat-label">课程总数</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-content">
            <div class="stat-number">{{ employmentCount }}</div>
            <div class="stat-label">就业人数</div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px;">
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>班级人数统计</span>
            </div>
          </template>
          <MyChart 
            chartType="bar" 
            :data="classStatsData" 
            :options="{ titleText: '各班级人数分布' }"
          />
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>学生性别分布</span>
            </div>
          </template>
          <MyChart 
            chartType="pie" 
            :data="genderStatsData" 
            :options="{ titleText: '学生性别比例' }"
          />
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px;">
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>成绩分布统计</span>
            </div>
          </template>
          <MyChart 
            chartType="bar" 
            :data="scoreStatsData" 
            :options="{ titleText: '全局成绩区间分布' }"
          />
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>就业薪资排名</span>
            </div>
          </template>
          <MyChart 
            chartType="bar" 
            :data="salaryStatsData" 
            :options="{ titleText: '全局薪资排名前5' }"
          />
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import MyChart from '@/components/MyChart.vue'
import { getStudents } from '@/api/student'
import { getClasses, getClassStats } from '@/api/class'
import { getCourses } from '@/api/course'
import { getEmploymentList } from '@/api/employment'
import { getScoreStats } from '@/api/score'
import { getStudentGenderStats } from '@/api/student'
import { getSalaryStats } from '@/api/employment'

// 统计数据
const studentCount = ref(0)
const classCount = ref(0)
const courseCount = ref(0)
const employmentCount = ref(0)

// 图表数据
const classStatsData = ref({
  xAxis: [],
  seriesData: []
})

const genderStatsData = ref({
  seriesData: []
})

const scoreStatsData = ref({
  xAxis: [],
  seriesData: []
})

const salaryStatsData = ref({
  xAxis: [],
  seriesData: []
})

// 获取统计数据
const getStatistics = async () => {
  console.log('开始执行getStatistics函数...')
  try {
    // 调用API获取真实数据
    console.log('调用API获取真实数据...')
    
    // 获取学生总数
    const studentsRes = await getStudents()
    studentCount.value = studentsRes.data?.length || 0
    console.log('学生总数:', studentCount.value)
    
    // 获取班级总数
    const classesRes = await getClasses()
    classCount.value = classesRes.data?.length || 0
    console.log('班级总数:', classCount.value)
    
    // 获取课程总数
    const coursesRes = await getCourses()
    courseCount.value = coursesRes.data?.length || 0
    console.log('课程总数:', courseCount.value)
    
    // 获取就业人数
    const employmentRes = await getEmploymentList()
    employmentCount.value = employmentRes.data?.length || 0
    console.log('就业人数:', employmentCount.value)
    
    // 获取班级统计数据
    const classStatsRes = await getClassStats()
    if (classStatsRes.data && classStatsRes.data.length > 0) {
      classStatsData.value = {
        xAxis: classStatsRes.data.map(item => item.class_name || item.class_id),
        seriesData: classStatsRes.data.map(item => item.total_students)
      }
    } else {
      classStatsData.value = {
        xAxis: ['无数据'],
        seriesData: [0]
      }
    }
    console.log('班级统计数据:', classStatsData.value)
    
    // 获取性别分布数据
    const genderStatsRes = await getStudentGenderStats()
    if (genderStatsRes.data) {
      genderStatsData.value = {
        seriesData: [
          { value: genderStatsRes.data.male || 0, name: '男生' },
          { value: genderStatsRes.data.female || 0, name: '女生' }
        ]
      }
    } else {
      genderStatsData.value = {
        seriesData: [
          { value: 0, name: '男生' },
          { value: 0, name: '女生' }
        ]
      }
    }
    console.log('性别分布数据:', genderStatsData.value)
    
    // 获取成绩分布数据
    const scoreStatsRes = await getScoreStats()
    if (scoreStatsRes.data && scoreStatsRes.data.length > 0) {
      scoreStatsData.value = {
        xAxis: scoreStatsRes.data.map(item => item.range),
        seriesData: scoreStatsRes.data.map(item => item.count)
      }
    } else {
      scoreStatsData.value = {
        xAxis: ['0-60', '60-70', '70-80', '80-90', '90-100'],
        seriesData: [0, 0, 0, 0, 0]
      }
    }
    console.log('成绩分布数据:', scoreStatsData.value)
    
    // 获取薪资排名数据
    const salaryStatsRes = await getSalaryStats()
    if (salaryStatsRes.data && salaryStatsRes.data.length > 0) {
      salaryStatsData.value = {
        xAxis: salaryStatsRes.data.map(item => item.name),
        seriesData: salaryStatsRes.data.map(item => item.salary)
      }
    } else {
      salaryStatsData.value = {
        xAxis: ['无数据'],
        seriesData: [0]
      }
    }
    console.log('薪资排名数据:', salaryStatsData.value)
    
    console.log('获取统计数据成功')
  } catch (error) {
    console.error('获取统计数据失败:', error)
    // 错误处理，设置默认数据
    studentCount.value = 0
    classCount.value = 0
    courseCount.value = 0
    employmentCount.value = 0
    
    classStatsData.value = {
      xAxis: ['无数据'],
      seriesData: [0]
    }
    genderStatsData.value = {
      seriesData: [
        { value: 0, name: '男生' },
        { value: 0, name: '女生' }
      ]
    }
    scoreStatsData.value = {
      xAxis: ['0-60', '60-70', '70-80', '80-90', '90-100'],
      seriesData: [0, 0, 0, 0, 0]
    }
    salaryStatsData.value = {
      xAxis: ['无数据'],
      seriesData: [0]
    }
  }
}

onMounted(() => {
  console.log('开始获取统计数据...')
  getStatistics()
})
</script>

<style scoped>
.dashboard {
  width: 100%;
}

.stat-card {
  height: 120px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.stat-content {
  text-align: center;
}

.stat-number {
  font-size: 32px;
  font-weight: bold;
  color: #409EFF;
}

.stat-label {
  font-size: 14px;
  color: #606266;
  margin-top: 8px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
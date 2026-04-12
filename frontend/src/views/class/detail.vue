<template>
  <div class="class-detail">
    <el-card shadow="hover">
      <template #header>
        <div class="card-header">
          <span>班级详情</span>
          <el-button type="primary" @click="goBack">返回</el-button>
        </div>
      </template>
      <el-form :model="classInfo" label-width="120px">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="班级ID">
              <el-input v-model="classInfo.class_id" disabled />
            </el-form-item>
            <el-form-item label="班级名称">
              <el-input v-model="classInfo.class_name" disabled />
            </el-form-item>
            <el-form-item label="班主任">
              <el-input :value="classInfo.teacher_name || classInfo.teacher_id" disabled />
            </el-form-item>
            <el-form-item label="开班时间">
              <el-input v-model="classInfo.start_date" disabled />
            </el-form-item>
            <el-form-item label="授课老师">
              <el-input 
                :value="courseTeachers.map(item => item.teacher_name).join(', ').length > 0 ? courseTeachers.map(item => item.teacher_name).join(', ') : '无'" 
                disabled 
              />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="总人数">
              <el-input v-model="classStats.total_students" disabled />
            </el-form-item>
            <el-form-item label="男生人数">
              <el-input v-model="classStats.male_count" disabled />
            </el-form-item>
            <el-form-item label="女生人数">
              <el-input v-model="classStats.female_count" disabled />
            </el-form-item>
          </el-col>
        </el-row>
      </el-form>
    </el-card>

    <el-row :gutter="20" style="margin-top: 20px;">
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>男女比例</span>
            </div>
          </template>
          <MyChart 
            chartType="pie" 
            :data="genderStatsData" 
            :options="{ titleText: '班级男女比例' }"
          />
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>就业人数比例</span>
            </div>
          </template>
          <MyChart 
            chartType="pie" 
            :data="employmentStatsData" 
            :options="{ titleText: '班级就业人数比例' }"
          />
        </el-card>
      </el-col>
    </el-row>

    <el-card shadow="hover" style="margin-top: 20px;">
      <template #header>
        <div class="card-header">
          <span>班级学生列表</span>
        </div>
      </template>
      <MyTable
        :data="students"
        :columns="studentColumns"
        :loading="loading"
        :total="studentTotal"
        :pageSize="pageSize"
        :currentPage="currentPage"
        @sizeChange="handleSizeChange"
        @currentChange="handleCurrentChange"
      >
        <template #action="{ row }">
          <el-button size="small" @click="handleStudentDetail(row)">
            详情
          </el-button>
        </template>
      </MyTable>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import MyTable from '@/components/MyTable.vue'
import MyChart from '@/components/MyChart.vue'
import { getClassById, getClassStats } from '@/api/class'
import { getStudents } from '@/api/student'
import { getEmploymentList } from '@/api/employment'
import { getClassCoursesByClassId } from '@/api/classCourse'
import { getTeachers } from '@/api/teacher'

const router = useRouter()
const route = useRoute()

const classInfo = ref({})
const classStats = ref({ total_students: 0, male_count: 0, female_count: 0 })
const students = ref([])
const loading = ref(false)
const studentTotal = ref(0)
const currentPage = ref(1)
const pageSize = ref(10)
const courseTeachers = ref([])
const teacherMap = ref(new Map())

// 图表数据
const genderStatsData = computed(() => {
  return [
    { name: '男生', value: classStats.value.male_count || 0 },
    { name: '女生', value: classStats.value.female_count || 0 }
  ]
})

const employmentStatsData = ref([
  { name: '已就业', value: 0 },
  { name: '未就业', value: 0 }
])

// 学生表格列
const studentColumns = [
  { prop: 'student_id', label: '学号', width: '120' },
  { prop: 'name', label: '姓名', width: '100' },
  { prop: 'age', label: '年龄', width: '80' },
  { prop: 'gender', label: '性别', width: '80' },
  { prop: 'hometown', label: '籍贯' },
  { prop: 'school', label: '毕业院校' },
  { prop: 'major', label: '专业' }
]

// 获取班级详情
const getClassDetail = async () => {
  loading.value = true
  try {
    const classId = route.params.id
    console.log('获取班级详情，ID:', classId)
    
    // 直接使用fetch测试API调用
    const statsResponse = await fetch('http://127.0.0.1:8001/classes/stats')
    const statsData = await statsResponse.json()
    console.log('直接fetch获取的班级统计信息:', statsData)
    
    if (statsData.data) {
      const classStat = statsData.data.find(item => item.class_id === classId)
      console.log('找到的班级统计信息:', classStat)
      if (classStat) {
        // 确保数据正确更新
        classStats.value = {
          total_students: classStat.total_students,
          male_count: classStat.male_count,
          female_count: classStat.female_count
        }
        console.log('更新后的classStats:', classStats.value)
        console.log('总人数:', classStats.value.total_students)
        console.log('男生人数:', classStats.value.male_count)
        console.log('女生人数:', classStats.value.female_count)
      }
    }

    // 获取班级详情
    const classRes = await getClassById(classId)
    console.log('班级详情响应:', classRes)
    classInfo.value = classRes.data || {}

    // 获取所有教师信息，建立教师ID到教师信息的映射
    await getTeachersInfo()

    // 获取班级的课程关联信息，即授课老师信息
    await getClassCourseTeachers(classId)

    // 获取班级学生列表
    await getClassStudents()

    // 获取就业统计数据
    await getEmploymentStats()
  } catch (error) {
    console.error('获取班级详情失败:', error)
  } finally {
    loading.value = false
  }
}

// 获取所有教师信息，建立教师ID到教师信息的映射
const getTeachersInfo = async () => {
  try {
    const res = await getTeachers()
    if (res.data) {
      // 清空现有映射
      teacherMap.value.clear()
      // 建立教师ID到教师信息的映射
      res.data.forEach(teacher => {
        teacherMap.value.set(teacher.teacher_id, teacher)
      })
    }
  } catch (error) {
    console.error('获取教师信息失败:', error)
  }
}

// 获取班级的课程关联信息，即授课老师信息
const getClassCourseTeachers = async (classId) => {
  try {
    const res = await getClassCoursesByClassId(classId)
    if (res.data) {
      // 处理课程关联信息，添加教师姓名
      courseTeachers.value = res.data.map(item => {
        const teacher = teacherMap.value.get(item.teacher_id)
        return {
          ...item,
          teacher_name: teacher ? teacher.name : item.teacher_id
        }
      })
    }
  } catch (error) {
    console.error('获取班级课程关联信息失败:', error)
  }
}

// 获取就业统计数据
const getEmploymentStats = async () => {
  try {
    const classId = route.params.id
    const res = await getEmploymentList()
    const classStudents = students.value
    const employedCount = res.data?.filter(item => 
      classStudents.some(student => student.student_id === item.student_id)
    ).length || 0
    const totalCount = classStudents.length
    employmentStatsData.value = [
      { name: '已就业', value: employedCount },
      { name: '未就业', value: totalCount - employedCount }
    ]
  } catch (error) {
    console.error('获取就业统计数据失败:', error)
  }
}

// 获取班级学生列表
const getClassStudents = async () => {
  try {
    const res = await getStudents()
    students.value = res.data?.filter(item => item.class_id === route.params.id) || []
    studentTotal.value = students.value.length
  } catch (error) {
    console.error('获取班级学生列表失败:', error)
  }
}

// 分页处理
const handleSizeChange = (size) => {
  pageSize.value = size
  getClassStudents()
}

const handleCurrentChange = (current) => {
  currentPage.value = current
  getClassStudents()
}

// 查看学生详情
const handleStudentDetail = (row) => {
  router.push(`/students/detail/${row.student_id}`)
}

// 返回列表页
const goBack = () => {
  router.push('/classes')
}

onMounted(() => {
  getClassDetail()
})
</script>

<style scoped>
.class-detail {
  width: 100%;
  max-width: 1200px;
  margin: 0 auto;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

:deep(.el-card__body) {
  padding: 20px;
}

/* 确保图表容器占满卡片 */
.el-card .my-chart {
  margin-bottom: 0;
}
</style>
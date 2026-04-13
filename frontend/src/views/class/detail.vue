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
          <span>班级授课情况</span>
          <el-button type="primary" @click="openAddCourseDialog">添加授课</el-button>
        </div>
      </template>
      <MyTable
        :data="courseTeachers"
        :columns="courseColumns"
        :loading="loading"
        :total="courseTeachers.length"
        :pageSize="10"
        :currentPage="1"
        :showPagination="false"
        :showAction="false"
      >
        <template #action="{ row }">
          <el-button size="small" @click="openEditCourseDialog(row)">
            编辑
          </el-button>
          <el-button size="small" type="danger" @click="deleteCourse(row.id)">
            删除
          </el-button>
        </template>
      </MyTable>
    </el-card>

    <!-- 添加授课对话框 -->
    <el-dialog
      v-model="addCourseDialogVisible"
      title="添加班级授课"
      width="500px"
    >
      <el-form :model="newCourseForm" label-width="100px">
        <el-form-item label="课程ID">
          <el-input v-model="newCourseForm.course_id" placeholder="请输入课程ID" />
        </el-form-item>
        <el-form-item label="教师ID">
          <el-input v-model="newCourseForm.teacher_id" placeholder="请输入教师ID" />
        </el-form-item>
        <el-form-item label="开始时间">
          <el-input v-model="newCourseForm.start_time" type="datetime-local" placeholder="请选择开始时间" />
        </el-form-item>
        <el-form-item label="结束时间">
          <el-input v-model="newCourseForm.end_time" type="datetime-local" placeholder="请选择结束时间" />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="addCourseDialogVisible = false">取消</el-button>
          <el-button type="primary" @click="addCourse">确定</el-button>
        </span>
      </template>
    </el-dialog>

    <!-- 编辑授课对话框 -->
    <el-dialog
      v-model="editCourseDialogVisible"
      title="编辑班级授课"
      width="500px"
    >
      <el-form :model="editCourseForm" label-width="100px">
        <el-form-item label="课程ID">
          <el-input v-model="editCourseForm.course_id" placeholder="请输入课程ID" />
        </el-form-item>
        <el-form-item label="教师ID">
          <el-input v-model="editCourseForm.teacher_id" placeholder="请输入教师ID" />
        </el-form-item>
        <el-form-item label="开始时间">
          <el-input v-model="editCourseForm.start_time" type="datetime-local" placeholder="请选择开始时间" />
        </el-form-item>
        <el-form-item label="结束时间">
          <el-input v-model="editCourseForm.end_time" type="datetime-local" placeholder="请选择结束时间" />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="editCourseDialogVisible = false">取消</el-button>
          <el-button type="primary" @click="updateCourse">确定</el-button>
        </span>
      </template>
    </el-dialog>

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
import { ElMessage } from 'element-plus'
import { getClassById, getClassStats } from '@/api/class'
import { getStudents } from '@/api/student'
import { getEmploymentList } from '@/api/employment'
import { getClassCoursesByClassId, createClassCourse, updateClassCourse, deleteClassCourse } from '@/api/classCourse'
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
const addCourseDialogVisible = ref(false)
const newCourseForm = ref({
  course_id: '',
  teacher_id: '',
  start_time: '',
  end_time: ''
})
const editCourseDialogVisible = ref(false)
const editCourseForm = ref({
  id: '',
  course_id: '',
  teacher_id: '',
  start_time: '',
  end_time: ''
})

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

// 课程表格列
const courseColumns = [
  { prop: 'course_id', label: '课程ID', width: '120' },
  { prop: 'course_name', label: '课程名称', width: '180' },
  { prop: 'teacher_id', label: '教师ID', width: '120' },
  { prop: 'teacher_name', label: '授课老师', width: '100' },
  { prop: 'start_time', label: '开始时间' },
  { prop: 'end_time', label: '结束时间' },
  { 
    label: '操作', 
    width: '150', 
    fixed: 'right',
    template: 'action'
  }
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

// 打开添加授课对话框
const openAddCourseDialog = () => {
  // 重置表单
  newCourseForm.value = {
    course_id: '',
    teacher_id: '',
    start_time: '',
    end_time: ''
  }
  addCourseDialogVisible.value = true
}

// 添加课程
const addCourse = async () => {
  try {
    const classId = route.params.id
    const { course_id, teacher_id, start_time, end_time } = newCourseForm.value
    
    // 验证表单
    if (!course_id || !teacher_id) {
      ElMessage.warning('请填写课程ID和教师ID')
      return
    }
    
    // 调用API创建班级课程关联
    await createClassCourse({
      class_id: classId,
      course_id,
      teacher_id,
      start_time,
      end_time
    })
    
    ElMessage.success('添加授课成功')
    
    // 关闭对话框
    addCourseDialogVisible.value = false
    
    // 重新获取班级课程关联信息
    await getClassCourseTeachers(classId)
  } catch (error) {
    console.error('添加授课失败:', error)
    ElMessage.error('添加授课失败，请重试')
  }
}

// 打开编辑授课对话框
const openEditCourseDialog = (row) => {
  // 填充表单数据
  editCourseForm.value = {
    id: row.id,
    course_id: row.course_id,
    teacher_id: row.teacher_id,
    start_time: row.start_time || '',
    end_time: row.end_time || ''
  }
  editCourseDialogVisible.value = true
}

// 更新课程
const updateCourse = async () => {
  try {
    const classId = route.params.id
    const { id, course_id, teacher_id, start_time, end_time } = editCourseForm.value
    
    // 验证表单
    if (!course_id || !teacher_id) {
      ElMessage.warning('请填写课程ID和教师ID')
      return
    }
    
    // 调用API更新班级课程关联
    await updateClassCourse(id, {
      class_id: classId,
      course_id,
      teacher_id,
      start_time,
      end_time
    })
    
    ElMessage.success('编辑授课成功')
    
    // 关闭对话框
    editCourseDialogVisible.value = false
    
    // 重新获取班级课程关联信息
    await getClassCourseTeachers(classId)
  } catch (error) {
    console.error('编辑授课失败:', error)
    ElMessage.error('编辑授课失败，请重试')
  }
}

// 删除课程
const deleteCourse = async (id) => {
  try {
    // 确认删除
    if (!confirm('确定要删除这条授课记录吗？')) {
      return
    }
    
    // 调用API删除班级课程关联
    await deleteClassCourse(id)
    
    ElMessage.success('删除授课成功')
    
    // 重新获取班级课程关联信息
    await getClassCourseTeachers(route.params.id)
  } catch (error) {
    console.error('删除授课失败:', error)
    ElMessage.error('删除授课失败，请重试')
  }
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
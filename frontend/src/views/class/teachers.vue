<template>
  <div class="class-teachers-management">
    <el-card shadow="hover" class="search-card">
      <template #header>
        <div class="card-header">
          <span>班级授课教师管理</span>
          <el-button type="primary" @click="handleAddClass">
            <el-icon><Plus /></el-icon> 新增班级
          </el-button>
        </div>
      </template>
      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="班级ID">
          <el-input v-model="searchForm.class_id" placeholder="请输入班级ID" />
        </el-form-item>
        <el-form-item label="班级名称">
          <el-input v-model="searchForm.class_name" placeholder="请输入班级名称" />
        </el-form-item>
        <el-form-item label="选择班级">
          <el-select v-model="selectedClass" placeholder="请选择班级" @change="handleClassChange">
            <el-option
              v-for="cls in classes"
              :key="cls.class_id"
              :label="cls.class_name"
              :value="cls"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="教师姓名">
          <el-input v-model="searchForm.teacher_name" placeholder="请输入教师姓名" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">查询</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card shadow="hover" class="management-card">
      <template #header>
        <div class="card-header">
          <span>授课教师管理</span>
          <el-button type="primary" @click="handleAddTeacher" :disabled="!selectedClass">
            <el-icon><Plus /></el-icon> 新增授课教师
          </el-button>
          <el-button type="danger" @click="handleBatchDelete" :disabled="selectedTeachers.length === 0">
            <el-icon><Delete /></el-icon> 批量删除
          </el-button>
        </div>
      </template>

      <!-- 教师列表 -->
      <el-table
        v-if="teachers.length > 0"
        :data="paginatedTeachers"
        style="width: 100%"
        @selection-change="handleSelectionChange"
      >
        <el-table-column type="selection" width="55" />
        <el-table-column prop="class_id" label="班级ID" width="120" />
        <el-table-column prop="class_name" label="班级名称" width="150" />
        <el-table-column prop="course_id" label="课程ID" width="120" />
        <el-table-column prop="course_name" label="课程名称" width="150" />
        <el-table-column prop="teacher_id" label="教师ID" width="120" />
        <el-table-column prop="teacher_name" label="教师姓名" width="150" />
        <el-table-column prop="start_time" label="开始时间" width="180">
          <template #default="scope">
            {{ formatDateTime(scope.row.start_time) }}
          </template>
        </el-table-column>
        <el-table-column prop="end_time" label="结束时间" width="180">
          <template #default="scope">
            {{ formatDateTime(scope.row.end_time) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150">
          <template #default="scope">
            <el-button type="primary" size="small" @click="handleEditTeacher(scope.row)">
              编辑
            </el-button>
            <el-button type="danger" size="small" @click="handleDeleteTeacher(scope.row)">
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页组件 -->
      <div v-if="teachers.length > 0" class="pagination-container">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :page-sizes="[10, 20, 50, 100]"
          layout="total, sizes, prev, pager, next, jumper"
          :total="total"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>

      <!-- 无数据提示 -->
      <div v-else class="no-class-tip">
        暂无授课教师数据
      </div>
    </el-card>

    <!-- 新增/编辑教师对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="dialogTitle"
      width="600px"
    >
      <el-form :model="teacherForm" :rules="teacherRules" ref="teacherFormRef">
        <el-form-item label="课程ID" prop="course_id">
          <el-input v-model="teacherForm.course_id" placeholder="请输入课程ID" />
        </el-form-item>
        <el-form-item label="教师" prop="teacher_id">
          <el-select v-model="teacherForm.teacher_id" placeholder="请选择教师">
            <el-option
              v-for="teacher in teachingTeachers"
              :key="teacher.teacher_id"
              :label="teacher.name"
              :value="teacher.teacher_id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="开始时间" prop="start_time">
          <el-date-picker
            v-model="teacherForm.start_time"
            type="datetime"
            placeholder="选择开始时间"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="结束时间" prop="end_time">
          <el-date-picker
            v-model="teacherForm.end_time"
            type="datetime"
            placeholder="选择结束时间"
            style="width: 100%"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="dialogVisible = false">取消</el-button>
          <el-button type="primary" @click="handleFormSubmit">确定</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { getClasses } from '@/api/class'
import { getClassCoursesByClassId, batchCreateClassCourses, batchUpdateClassCourses, batchDeleteClassCourses, deleteClassCourse, createClassCourse, updateClassCourse } from '@/api/classCourse'
import { getTeachers } from '@/api/teacher'
import { Plus, Delete } from '@element-plus/icons-vue'
import { ElMessageBox, ElMessage } from 'element-plus'

const router = useRouter()

// 搜索表单
const searchForm = ref({
  class_id: '',
  class_name: '',
  teacher_name: ''
})

// 班级表单
const classForm = ref({})

// 教师表单
const teacherForm = ref({
  course_id: '',
  teacher_id: '',
  start_time: '',
  end_time: ''
})

// 表单验证规则
const teacherRules = {
  course_id: [
    { required: true, message: '请输入课程ID', trigger: 'blur' }
  ],
  teacher_id: [
    { required: true, message: '请选择教师', trigger: 'blur' }
  ],
  start_time: [
    { required: true, message: '请选择开始时间', trigger: 'blur' }
  ],
  end_time: [
    { required: true, message: '请选择结束时间', trigger: 'blur' }
  ]
}

// 响应式变量
const classes = ref([])
const teachers = ref([])
const teachingTeachers = ref([])
const selectedClass = ref(null)
const selectedTeachers = ref([])
const dialogVisible = ref(false)
const dialogTitle = ref('新增授课教师')
const teacherFormRef = ref(null)
const currentTeacher = ref(null)

// 分页相关变量
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)

// 格式化日期时间
const formatDateTime = (dateTime) => {
  if (!dateTime) return ''
  const date = new Date(dateTime)
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit'
  })
}

// 分页数据计算属性
const paginatedTeachers = computed(() => {
  const start = (currentPage.value - 1) * pageSize.value
  const end = start + pageSize.value
  return teachers.value.slice(start, end)
})

// 分页处理
const handleSizeChange = (size) => {
  pageSize.value = size
  currentPage.value = 1
}

const handleCurrentChange = (current) => {
  currentPage.value = current
}

// 处理班级选择变化
const handleClassChange = async () => {
  if (selectedClass.value) {
    await getClassTeachers(selectedClass.value.class_id)
    // 重置分页参数
    currentPage.value = 1
    pageSize.value = 10
  } else {
    await getAllClassTeachers()
    // 重置分页参数
    currentPage.value = 1
    pageSize.value = 10
  }
}

// 获取班级列表
const getClassList = async () => {
  try {
    const res = await getClasses()
    classes.value = res.data || []
  } catch (error) {
    console.error('获取班级列表失败:', error)
    ElMessage.error('获取班级列表失败')
  }
}

// 获取授课老师列表
const getTeachingTeachers = async () => {
  try {
    const res = await getTeachers({ role: 1 }) // 1 表示授课老师
    teachingTeachers.value = res.data || []
  } catch (error) {
    console.error('获取授课老师列表失败:', error)
    ElMessage.error('获取授课老师列表失败')
  }
}

// 获取班级的授课老师信息
const getClassTeachers = async (classId) => {
  try {
    const res = await getClassCoursesByClassId(classId)
    const classTeachers = res.data || []
    // 为每个教师添加班级信息
    const selectedClassInfo = classes.value.find(cls => cls.class_id === classId)
    if (selectedClassInfo) {
      classTeachers.forEach(teacher => {
        teacher.class_id = selectedClassInfo.class_id
        teacher.class_name = selectedClassInfo.class_name
      })
    }
    teachers.value = classTeachers
    total.value = teachers.value.length
  } catch (error) {
    console.error('获取班级授课老师信息失败:', error)
    ElMessage.error('获取班级授课老师信息失败')
  }
}

// 获取所有班级的授课老师信息
const getAllClassTeachers = async () => {
  try {
    const allTeachers = []
    for (const cls of classes.value) {
      const res = await getClassCoursesByClassId(cls.class_id)
      const classTeachers = res.data || []
      // 为每个教师添加班级信息
      classTeachers.forEach(teacher => {
        teacher.class_id = cls.class_id
        teacher.class_name = cls.class_name
      })
      allTeachers.push(...classTeachers)
    }
    teachers.value = allTeachers
    total.value = teachers.value.length
  } catch (error) {
    console.error('获取所有班级授课老师信息失败:', error)
    ElMessage.error('获取所有班级授课老师信息失败')
  }
}

// 搜索班级
const handleSearch = async () => {
  try {
    // 这里简化处理，实际应该调用后端的搜索接口
    const res = await getClasses()
    let filteredClasses = res.data || []
    
    if (searchForm.value.class_id) {
      filteredClasses = filteredClasses.filter(item => item.class_id.includes(searchForm.value.class_id))
    }
    if (searchForm.value.class_name) {
      filteredClasses = filteredClasses.filter(item => item.class_name.includes(searchForm.value.class_name))
    }
    
    classes.value = filteredClasses
  } catch (error) {
    console.error('搜索班级失败:', error)
    ElMessage.error('搜索班级失败')
  }
}

// 重置搜索
const handleReset = () => {
  searchForm.value.class_id = ''
  searchForm.value.class_name = ''
  searchForm.value.teacher_name = ''
  getClassList()
}

// 新增班级
const handleAddClass = () => {
  router.push('/classes')
}

// 新增授课教师
const handleAddTeacher = () => {
  dialogTitle.value = '新增授课教师'
  currentTeacher.value = null
  teacherForm.value = {
    course_id: '',
    teacher_id: '',
    start_time: '',
    end_time: ''
  }
  dialogVisible.value = true
}

// 编辑授课教师
const handleEditTeacher = (row) => {
  dialogTitle.value = '编辑授课教师'
  currentTeacher.value = row
  teacherForm.value = {
    course_id: row.course_id,
    teacher_id: row.teacher_id,
    start_time: row.start_time,
    end_time: row.end_time
  }
  dialogVisible.value = true
}

// 删除授课教师
const handleDeleteTeacher = (row) => {
  ElMessageBox.confirm('确定要删除该授课教师吗？', '警告', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await deleteClassCourse(row.class_id, row.course_id)
      ElMessage.success('删除成功')
      await getClassTeachers(selectedClass.value.class_id)
      // 保持分页参数不变
    } catch (error) {
      console.error('删除授课教师失败:', error)
      ElMessage.error('删除失败')
    }
  }).catch(() => {
    // 取消删除
  })
}

// 批量删除授课教师
const handleBatchDelete = () => {
  ElMessageBox.confirm(`确定要删除选中的 ${selectedTeachers.value.length} 个授课教师吗？`, '警告', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      const classCoursePairs = selectedTeachers.value.map(item => ({
        class_id: item.class_id,
        course_id: item.course_id
      }))
      await batchDeleteClassCourses(classCoursePairs)
      ElMessage.success('批量删除成功')
      await getClassTeachers(selectedClass.value.class_id)
      selectedTeachers.value = []
      // 保持分页参数不变
    } catch (error) {
      console.error('批量删除授课教师失败:', error)
      ElMessage.error('批量删除失败')
    }
  }).catch(() => {
    // 取消删除
  })
}

// 处理选择变化
const handleSelectionChange = (val) => {
  selectedTeachers.value = val
}

// 提交表单
const handleFormSubmit = async () => {
  try {
    await teacherFormRef.value.validate()
    
    // 验证时间逻辑合理性
    if (teacherForm.value.start_time >= teacherForm.value.end_time) {
      ElMessage.error('开始时间必须小于结束时间')
      return
    }
    
    // 验证时间冲突
    const timeConflict = teachers.value.some(item => {
      if (currentTeacher.value && item.id === currentTeacher.value.id) {
        return false
      }
      return (
        (teacherForm.value.start_time >= item.start_time && teacherForm.value.start_time < item.end_time) ||
        (teacherForm.value.end_time > item.start_time && teacherForm.value.end_time <= item.end_time) ||
        (teacherForm.value.start_time <= item.start_time && teacherForm.value.end_time >= item.end_time)
      )
    })
    
    if (timeConflict) {
      ElMessage.error('时间安排与现有课程冲突')
      return
    }
    
    const classId = selectedClass.value.class_id
    const teacherData = {
      class_id: classId,
      course_id: teacherForm.value.course_id,
      teacher_id: teacherForm.value.teacher_id,
      start_time: teacherForm.value.start_time,
      end_time: teacherForm.value.end_time
    }
    
    if (currentTeacher.value) {
      // 编辑
      await updateClassCourse(currentTeacher.value.class_id, currentTeacher.value.course_id, teacherData)
      ElMessage.success('更新成功')
    } else {
      // 新增
      await createClassCourse(teacherData)
      ElMessage.success('新增成功')
    }
    
    dialogVisible.value = false
    await getClassTeachers(classId)
    // 保持分页参数不变
  } catch (error) {
    console.error('提交表单失败:', error)
    ElMessage.error('操作失败')
  }
}

// 初始化
onMounted(async () => {
  await getClassList()
  await getTeachingTeachers()
  // 默认获取所有班级的授课老师信息
  await getAllClassTeachers()
})
</script>

<style scoped>
.class-teachers-management {
  width: 100%;
  max-width: 1200px;
  margin: 0 auto;
}

.search-card {
  margin-bottom: 20px;
}

.management-card {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.search-form {
  margin-bottom: 10px;
}

.class-select-form {
  margin-bottom: 20px;
}

.no-class-tip {
  text-align: center;
  padding: 50px 0;
  color: #909399;
  font-size: 16px;
}

.pagination-container {
  display: flex;
  justify-content: flex-end;
  margin-top: 20px;
}

.dialog-footer {
  display: flex;
  justify-content: flex-end;
}
</style>

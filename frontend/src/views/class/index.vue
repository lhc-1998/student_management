<template>
  <div class="class-management">
    <el-card shadow="hover" class="search-card">
      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="班级ID">
          <el-input v-model="searchForm.class_id" placeholder="请输入班级ID" />
        </el-form-item>
        <el-form-item label="班级名称">
          <el-input v-model="searchForm.class_name" placeholder="请输入班级名称" />
        </el-form-item>
        <el-form-item label="班主任">
          <el-select v-model="searchForm.teacher_id" placeholder="请选择班主任" @change="handleTeacherSelect">
            <el-option
              v-for="teacher in teachers"
              :key="teacher.teacher_id"
              :label="`${teacher.name} (${teacher.teacher_id})`"
              :value="teacher.teacher_id"
            />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">查询</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
      <el-button type="primary" @click="handleAdd" style="margin-top: 10px;">
        <el-icon><Plus /></el-icon> 新增班级
      </el-button>
    </el-card>

    <MyTable
      :data="classes"
      :columns="columns"
      :loading="loading"
      :total="total"
      :pageSize="pageSize"
      :currentPage="currentPage"
      @sizeChange="handleSizeChange"
      @currentChange="handleCurrentChange"
    >
      <template #action="{ row }">
        <el-button type="primary" size="small" @click="handleEdit(row)">
          编辑
        </el-button>
        <el-button type="danger" size="small" @click="handleDelete(row)">
          删除
        </el-button>
        <el-button size="small" @click="handleDetail(row)">
          详情
        </el-button>
      </template>
    </MyTable>

    <!-- 新增/编辑对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="dialogTitle"
      width="500px"
    >
      <MyForm
        :form="form"
        :formItems="formItems"
        :rules="rules"
        @submit="handleFormSubmit"
        @cancel="dialogVisible = false"
      />
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, reactive } from 'vue'
import { useRouter } from 'vue-router'
import MyTable from '@/components/MyTable.vue'
import MyForm from '@/components/MyForm.vue'
import { getClasses, createClass, updateClass, deleteClass } from '@/api/class'
import { getClassCoursesByClassId } from '@/api/classCourse'
import { getTeachers } from '@/api/teacher'
import { Plus } from '@element-plus/icons-vue'
import { ElMessageBox, ElMessage } from 'element-plus'

const router = useRouter()

// 搜索表单
const searchForm = reactive({
  class_id: '',
  class_name: '',
  teacher_id: ''
})

// 表格数据
const classes = ref([])
const loading = ref(false)
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(10)
const teachers = ref([])
const teacherMap = ref(new Map())
const classCourseMap = ref(new Map())

// 对话框
const dialogVisible = ref(false)
const dialogTitle = ref('新增班级')

// 表单数据
const form = reactive({
  class_id: '',
  class_name: '',
  teacher_id: '',
  start_date: ''
})

// 表单验证规则
const rules = {
  class_id: [
    { required: true, message: '请输入班级ID', trigger: 'blur' }
  ],
  class_name: [
    { required: true, message: '请输入班级名称', trigger: 'blur' }
  ],
  teacher_id: [
    { required: true, message: '请输入班主任ID', trigger: 'blur' }
  ]
}

// 表单项目
const formItems = [
  { prop: 'class_id', label: '班级ID', type: 'input', placeholder: '请输入班级ID' },
  { prop: 'class_name', label: '班级名称', type: 'input', placeholder: '请输入班级名称' },
  { prop: 'teacher_id', label: '班主任ID', type: 'input', placeholder: '请输入班主任ID' },
  { prop: 'start_date', label: '开班时间', type: 'date' }
]

// 表格列
const columns = [
  { prop: 'class_id', label: '班级ID', width: '120' },
  { prop: 'class_name', label: '班级名称', width: '150' },
  { prop: 'teacher_id', label: '班主任ID', width: '120' },
  { 
    prop: 'course_teachers', 
    label: '授课老师', 
    width: '200',
    formatter: (row) => {
      const courseTeachers = classCourseMap.value.get(row.class_id) || []
      return courseTeachers.map(item => item.teacher_name).join(', ')
    }
  },
  { prop: 'start_date', label: '开班时间', width: '150' }
]

// 获取班级列表
const getClassList = async () => {
  loading.value = true
  try {
    // 获取所有教师信息，建立教师ID到教师信息的映射
    await getTeachersInfo()
    
    const res = await getClasses({ skip: (currentPage.value - 1) * pageSize.value, limit: pageSize.value })
    const classList = res.data || []
    
    // 为每个班级获取课程关联信息，即授课老师信息
    for (const cls of classList) {
      await getClassCourseTeachers(cls.class_id)
    }
    
    classes.value = classList
    total.value = classes.value.length
  } catch (error) {
    console.error('获取班级列表失败:', error)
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
      // 更新教师列表，用于班主任选择，只显示role=2的班主任
      teachers.value = res.data.filter(teacher => teacher.role === 2)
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
      const courseTeachers = res.data.map(item => {
        const teacher = teacherMap.value.get(item.teacher_id)
        return {
          ...item,
          teacher_name: teacher ? teacher.name : item.teacher_id
        }
      })
      // 存储班级的课程关联信息
      classCourseMap.value.set(classId, courseTeachers)
    }
  } catch (error) {
    console.error('获取班级课程关联信息失败:', error)
  }
}

// 处理班主任选择
const handleTeacherSelect = (teacherId) => {
  // 查找选中的班主任信息
  const selectedTeacher = teachers.value.find(teacher => teacher.teacher_id === teacherId)
  if (selectedTeacher) {
    // 选择的班主任信息会自动显示在输入框中，无需额外提示
    console.log('已选择班主任：', selectedTeacher.name, '(', selectedTeacher.teacher_id, ')')
  }
}

// 搜索班级
const handleSearch = async () => {
  loading.value = true
  try {
    // 过滤掉空值
    const filters = Object.fromEntries(
      Object.entries(searchForm).filter(([_, value]) => value !== '')
    )
    if (Object.keys(filters).length > 0) {
      // 这里简化处理，实际应该调用后端的搜索接口
      const res = await getClasses()
      classes.value = res.data?.filter(item => {
        return Object.entries(filters).every(([key, value]) => {
          // 对于班级ID，使用精确匹配
          if (key === 'class_id') {
            return item[key] === value
          }
          // 对于其他字段，使用包含匹配
          return item[key]?.includes(value)
        })
      }) || []
      total.value = classes.value.length
      
      // 搜索结果反馈
      if (classes.value.length === 0) {
        ElMessage.info('未找到符合条件的班级')
      } else {
        ElMessage.success(`找到 ${classes.value.length} 个符合条件的班级`)
      }
    } else {
      await getClassList()
      ElMessage.info('显示所有班级')
    }
  } catch (error) {
    console.error('搜索班级失败:', error)
    ElMessage.error('搜索失败，请重试')
  } finally {
    loading.value = false
  }
}

// 重置搜索
const handleReset = () => {
  Object.keys(searchForm).forEach(key => {
    searchForm[key] = ''
  })
  getClassList()
}

// 分页处理
const handleSizeChange = (size) => {
  pageSize.value = size
  getClassList()
}

const handleCurrentChange = (current) => {
  currentPage.value = current
  getClassList()
}

// 新增班级
const handleAdd = () => {
  dialogTitle.value = '新增班级'
  // 重置表单
  Object.keys(form).forEach(key => {
    form[key] = ''
  })
  dialogVisible.value = true
}

// 编辑班级
const handleEdit = (row) => {
  dialogTitle.value = '编辑班级'
  // 填充表单
  Object.keys(form).forEach(key => {
    form[key] = row[key] || ''
  })
  dialogVisible.value = true
}

// 删除班级
const handleDelete = (row) => {
  ElMessageBox.confirm('确定要删除该班级吗？', '警告', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await deleteClass(row.class_id)
      ElMessage.success('删除成功')
      getClassList()
    } catch (error) {
      console.error('删除班级失败:', error)
      ElMessage.error('删除失败')
    }
  }).catch(() => {
    // 取消删除
  })
}

// 查看详情
const handleDetail = (row) => {
  router.push(`/classes/detail/${row.class_id}`)
}

// 提交表单
const handleFormSubmit = async () => {
  try {
    if (dialogTitle.value === '新增班级') {
      await createClass(form)
      ElMessage.success('新增成功')
    } else {
      await updateClass(form.class_id, form)
      ElMessage.success('更新成功')
    }
    dialogVisible.value = false
    getClassList()
  } catch (error) {
    console.error('提交表单失败:', error)
    ElMessage.error('操作失败')
  }
}

onMounted(async () => {
  // 先加载教师列表，再加载班级列表
  await getTeachersInfo()
  await getClassList()
})
</script>

<style scoped>
.class-management {
  width: 100%;
}

.search-card {
  margin-bottom: 20px;
}

.search-form {
  margin-bottom: 10px;
}
</style>
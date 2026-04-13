<template>
  <div class="student-management">
    <el-card shadow="hover" class="search-card">
      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="学号">
          <el-input v-model="searchForm.student_id" placeholder="请输入学号" />
        </el-form-item>
        <el-form-item label="姓名">
          <el-input v-model="searchForm.name" placeholder="请输入姓名" />
        </el-form-item>
        <el-form-item label="班级">
          <el-input v-model="searchForm.class_name" placeholder="请输入班级名称" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">查询</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
      <el-button type="primary" @click="handleAdd" style="margin-top: 10px;">
        <el-icon><Plus /></el-icon> 新增学生
      </el-button>
    </el-card>

    <MyTable
      :data="students"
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
import { getStudents, createStudent, updateStudent, deleteStudent, queryStudents } from '@/api/student'
import { getTeachers } from '@/api/teacher'
import { getClasses } from '@/api/class'
import { Plus } from '@element-plus/icons-vue'
import { ElMessageBox, ElMessage } from 'element-plus'

const router = useRouter()

// 搜索表单
const searchForm = reactive({
  student_id: '',
  name: '',
  class_name: ''
})

// 表格数据
const students = ref([])
const loading = ref(false)
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(10)

// 对话框
const dialogVisible = ref(false)
const dialogTitle = ref('新增学生')

// 表单数据
const form = reactive({
  student_id: '',
  name: '',
  class_id: '',
  advisor_id: '',
  age: null,
  gender: '',
  hometown: '',
  school: '',
  major: '',
  enrollment_date: '',
  graduation_date: '',
  education: ''
})

// 顾问教师列表
const consultantTeachers = ref([])

// 班级列表
const classes = ref([])
const classMap = ref(new Map())

// 表单验证规则
const rules = {
  student_id: [
    { required: true, message: '请输入学号', trigger: 'blur' }
  ],
  name: [
    { required: true, message: '请输入姓名', trigger: 'blur' }
  ],
  class_id: [
    { required: true, message: '请输入班级ID', trigger: 'blur' }
  ]
}

// 表单项目
const formItems = [
  { prop: 'student_id', label: '学号', type: 'input', placeholder: '请输入学号' },
  { prop: 'name', label: '姓名', type: 'input', placeholder: '请输入姓名' },
  { prop: 'class_id', label: '班级ID', type: 'input', placeholder: '请输入班级ID' },
  { prop: 'advisor_id', label: '顾问教师', type: 'select', placeholder: '请选择顾问教师', options: consultantTeachers },
  { prop: 'age', label: '年龄', type: 'number', min: 0, max: 100 },
  { prop: 'gender', label: '性别', type: 'radio', options: [{ label: '男', value: '男' }, { label: '女', value: '女' }] },
  { prop: 'hometown', label: '籍贯', type: 'input', placeholder: '请输入籍贯' },
  { prop: 'school', label: '毕业院校', type: 'input', placeholder: '请输入毕业院校' },
  { prop: 'major', label: '专业', type: 'input', placeholder: '请输入专业' },
  { prop: 'enrollment_date', label: '入学日期', type: 'date' },
  { prop: 'graduation_date', label: '毕业日期', type: 'date' },
  { prop: 'education', label: '学历', type: 'input', placeholder: '请输入学历' }
]

// 表格列
const columns = [
  { prop: 'student_id', label: '学号', width: '120' },
  { prop: 'name', label: '姓名', width: '100' },
  { 
    prop: 'class_id', 
    label: '班级名称', 
    width: '150',
    formatter: (row) => {
      return classMap.value.get(row.class_id) || row.class_id
    }
  },
  { prop: 'age', label: '年龄', width: '80' },
  { prop: 'gender', label: '性别', width: '80' },
  { prop: 'hometown', label: '籍贯' },
  { prop: 'school', label: '毕业院校' },
  { prop: 'major', label: '专业' },
  { prop: 'enrollment_date', label: '入学日期', width: '150' },
  { prop: 'graduation_date', label: '毕业日期', width: '150' },
  { prop: 'education', label: '学历', width: '100' }
]

// 获取学生列表
const getStudentList = async () => {
  loading.value = true
  try {
    const res = await getStudents({ skip: (currentPage.value - 1) * pageSize.value, limit: pageSize.value })
    students.value = res.data || []
    total.value = res.data?.length || 0
  } catch (error) {
    console.error('获取学生列表失败:', error)
  } finally {
    loading.value = false
  }
}

// 获取顾问教师列表
const loadConsultantTeachers = async () => {
  try {
    const res = await getTeachers()
    // 只筛选角色为顾问的教师（role === 3）
    consultantTeachers.value = res.data
      .filter(teacher => teacher.role === 3)
      .map(teacher => ({
        label: `${teacher.name} (${teacher.teacher_id})`,
        value: teacher.teacher_id
      }))
  } catch (error) {
    console.error('获取顾问教师列表失败:', error)
  }
}

// 获取班级列表
const loadClasses = async () => {
  try {
    const res = await getClasses()
    classes.value = res.data || []
    // 建立班级ID到班级名称的映射
    classMap.value.clear()
    classes.value.forEach(cls => {
      classMap.value.set(cls.class_id, cls.class_name)
    })
  } catch (error) {
    console.error('获取班级列表失败:', error)
  }
}

// 搜索学生
const handleSearch = async () => {
  loading.value = true
  try {
    // 过滤掉空值
    const filters = Object.fromEntries(
      Object.entries(searchForm).filter(([_, value]) => value !== '')
    )
    
    // 如果搜索条件包含班级名称，将其转换为班级ID
    if (filters.class_name) {
      const className = filters.class_name
      delete filters.class_name
      
      // 查找匹配的班级ID
      const matchedClasses = classes.value.filter(cls => 
        cls.class_name.includes(className)
      )
      
      if (matchedClasses.length > 0) {
        // 如果找到匹配的班级，使用第一个匹配的班级ID
        filters.class_id = matchedClasses[0].class_id
      } else {
        // 如果没有找到匹配的班级，返回空结果
        students.value = []
        total.value = 0
        loading.value = false
        ElMessage.info('未找到符合条件的班级')
        return
      }
    }
    
    if (Object.keys(filters).length > 0) {
      const res = await queryStudents(filters)
      students.value = res.data || []
      total.value = res.data?.length || 0
      
      // 搜索结果反馈
      if (students.value.length === 0) {
        ElMessage.info('未找到符合条件的学生')
      } else {
        ElMessage.success(`找到 ${students.value.length} 个符合条件的学生`)
      }
    } else {
      await getStudentList()
      ElMessage.info('显示所有学生')
    }
  } catch (error) {
    console.error('搜索学生失败:', error)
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
  getStudentList()
}

// 分页处理
const handleSizeChange = (size) => {
  pageSize.value = size
  getStudentList()
}

const handleCurrentChange = (current) => {
  currentPage.value = current
  getStudentList()
}

// 新增学生
const handleAdd = () => {
  dialogTitle.value = '新增学生'
  // 重置表单
  Object.keys(form).forEach(key => {
    form[key] = ''
  })
  form.age = null
  dialogVisible.value = true
}

// 编辑学生
const handleEdit = (row) => {
  dialogTitle.value = '编辑学生'
  // 填充表单
  Object.keys(form).forEach(key => {
    form[key] = row[key] || ''
  })
  form.age = row.age || null
  dialogVisible.value = true
}

// 删除学生
const handleDelete = (row) => {
  ElMessageBox.confirm('确定要删除该学生吗？', '警告', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await deleteStudent(row.student_id)
      ElMessage.success('删除成功')
      getStudentList()
    } catch (error) {
      console.error('删除学生失败:', error)
      ElMessage.error('删除失败')
    }
  }).catch(() => {
    // 取消删除
  })
}

// 查看详情
const handleDetail = (row) => {
  router.push(`/students/detail/${row.student_id}`)
}

// 提交表单
const handleFormSubmit = async () => {
  try {
    // 确保 age 是数字类型
    if (form.age !== '' && form.age !== null) {
      form.age = parseInt(form.age)
    } else {
      form.age = null
    }
    
    if (dialogTitle.value === '新增学生') {
      await createStudent(form)
      ElMessage.success('新增成功')
    } else {
      await updateStudent(form.student_id, form)
      ElMessage.success('更新成功')
    }
    dialogVisible.value = false
    getStudentList()
  } catch (error) {
    console.error('提交表单失败:', error)
    ElMessage.error('操作失败')
  }
}

onMounted(() => {
  getStudentList()
  loadConsultantTeachers()
  loadClasses()
})
</script>

<style scoped>
.student-management {
  width: 100%;
}

.search-card {
  margin-bottom: 20px;
}

.search-form {
  margin-bottom: 10px;
}
</style>
<template>
  <div class="teacher-management">
    <el-card shadow="hover" class="search-card">
      <template #header>
        <div class="card-header">
          <span>老师管理</span>
        </div>
      </template>
      
      <div class="search-bar">
        <el-input
          v-model="searchForm.name"
          placeholder="请输入老师姓名"
          style="width: 200px; margin-right: 10px"
        />
        <el-button type="primary" @click="handleSearch">搜索</el-button>
      </div>
      
      <el-button type="primary" @click="handleAdd" style="margin-top: 10px;">
        新增老师
      </el-button>
    </el-card>
    
    <MyTable
      :data="teacherList"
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
      </template>
    </MyTable>
    
    <!-- 新增/编辑对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="dialogType === 'add' ? '新增老师' : '编辑老师'"
      width="500px"
    >
      <MyForm
        :form="form"
        :formItems="formItems"
        :rules="rules"
        @submit="handleSubmit"
        @cancel="dialogVisible = false"
      />
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import MyTable from '@/components/MyTable.vue'
import MyForm from '@/components/MyForm.vue'
import { getTeachers, createTeacher, updateTeacher, deleteTeacher } from '@/api/teacher'

// 表格数据
const teacherList = ref([])
const loading = ref(false)
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)

// 搜索表单
const searchForm = reactive({
  name: ''
})

// 对话框
const dialogVisible = ref(false)
const dialogType = ref('add')
const formRef = ref(null)

// 表单数据
const form = reactive({
  id: '',
  teacher_id: '',
  name: '',
  phone: '',
  email: '',
  role: 2 // 默认值为2，表示班主任
})

// 表单字段定义
const formItems = [
  { prop: 'teacher_id', label: '工号', type: 'input', placeholder: '请输入工号' },
  { prop: 'name', label: '姓名', type: 'input', placeholder: '请输入姓名' },
  { prop: 'phone', label: '电话', type: 'input', placeholder: '请输入电话' },
  { prop: 'email', label: '邮箱', type: 'input', placeholder: '请输入邮箱' },
  { 
    prop: 'role', 
    label: '身份', 
    type: 'select', 
    placeholder: '请选择身份',
    options: [
      { value: 1, label: '授课老师' },
      { value: 2, label: '班主任' },
      { value: 3, label: '顾问' }
    ]
  }
]

// 表单验证规则
const rules = {
  teacher_id: [{ required: true, message: '请输入工号', trigger: 'blur' }],
  name: [{ required: true, message: '请输入姓名', trigger: 'blur' }],
  phone: [{ required: true, message: '请输入电话', trigger: 'blur' }],
  email: [{ required: true, message: '请输入邮箱', trigger: 'blur' }],
  role: [{ required: true, message: '请选择身份', trigger: 'change' }]
}

// 身份格式化函数
const formatRole = (row) => {
  // 优先使用后端返回的 role_name 字段
  if (row.role_name) {
    return row.role_name
  }
  // 兼容旧数据
  switch (row.role) {
    case 1:
      return '授课老师'
    case 2:
      return '班主任'
    case 3:
      return '顾问'
    default:
      return '未知'
  }
}

// 表格列定义
const columns = [
  { label: '工号', prop: 'teacher_id' },
  { label: '姓名', prop: 'name' },
  { label: '电话', prop: 'phone' },
  { label: '邮箱', prop: 'email' },
  { label: '身份', prop: 'role', formatter: formatRole }
]

// 获取教师列表
const getTeacherList = async () => {
  loading.value = true
  try {
    const res = await getTeachers({ skip: (currentPage.value - 1) * pageSize.value, limit: pageSize.value })
    if (res.code === 200) {
      teacherList.value = res.data
      total.value = res.data.length
    }
  } catch (error) {
    console.error('获取教师列表失败:', error)
  } finally {
    loading.value = false
  }
}

// 分页变化
const handleSizeChange = (size) => {
  pageSize.value = size
  getTeacherList()
}

const handleCurrentChange = (current) => {
  currentPage.value = current
  getTeacherList()
}

// 搜索
const handleSearch = () => {
  currentPage.value = 1
  getTeacherList()
}

// 添加
const handleAdd = () => {
  dialogType.value = 'add'
  Object.keys(form).forEach(key => {
    if (key === 'role') {
      form[key] = 2 // 默认值为2，表示班主任
    } else {
      form[key] = ''
    }
  })
  dialogVisible.value = true
}

// 编辑
const handleEdit = (row) => {
  dialogType.value = 'edit'
  Object.assign(form, row)
  dialogVisible.value = true
}

// 删除
const handleDelete = (row) => {
  ElMessageBox.confirm('确定要删除这个老师吗？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      const res = await deleteTeacher(row.id)
      if (res.code === 200) {
        ElMessage.success('删除成功')
        getTeacherList()
      }
    } catch (error) {
      console.error('删除失败:', error)
    }
  })
}

// 提交
const handleSubmit = async (formData) => {
  try {
    let res
    if (dialogType.value === 'add') {
      res = await createTeacher(formData)
    } else {
      res = await updateTeacher(formData.id, formData)
    }
    if (res.code === 200) {
      ElMessage.success(dialogType.value === 'add' ? '新增成功' : '更新成功')
      dialogVisible.value = false
      getTeacherList()
    }
  } catch (error) {
    console.error('提交失败:', error)
  }
}

// 导入Element Plus组件
import { ElMessage, ElMessageBox } from 'element-plus'

onMounted(() => {
  getTeacherList()
})
</script>

<style scoped>
.teacher-management {
  width: 100%;
}

.search-card {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.search-bar {
  margin-bottom: 10px;
}
</style>
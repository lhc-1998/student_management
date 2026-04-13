<template>
  <div class="employment-management">
    <el-card shadow="hover" class="search-card">
      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="学生ID">
          <el-input v-model="searchForm.student_id" placeholder="请输入学生ID" />
        </el-form-item>
        <el-form-item label="公司名称">
          <el-input v-model="searchForm.company_name" placeholder="请输入公司名称" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">查询</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
      <el-button type="primary" @click="handleAdd" style="margin-top: 10px;">
        <el-icon><Plus /></el-icon> 新增就业信息
      </el-button>
    </el-card>

    <MyTable
      :data="employmentList"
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

    <!-- 统计信息 -->
    <el-card shadow="hover" style="margin-top: 20px;">
      <template #header>
        <div class="card-header">
          <span>就业统计</span>
        </div>
      </template>
      <el-row :gutter="20">
        <el-col :span="8">
          <el-button type="primary" @click="handleSalaryStats">薪资排名前5</el-button>
        </el-col>
        <el-col :span="8">
          <el-button type="primary" @click="handleDurationStats">就业时长统计</el-button>
        </el-col>
        <el-col :span="8">
          <el-button type="primary" @click="handleClassDurationStats">班级平均就业时长</el-button>
        </el-col>
      </el-row>
    </el-card>

    <!-- 统计结果对话框 -->
    <el-dialog
      v-model="statsDialogVisible"
      :title="statsDialogTitle"
      width="800px"
    >
      <MyTable
        :data="statsData"
        :columns="statsColumns"
        :loading="statsLoading"
        :showPagination="false"
      />
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, reactive } from 'vue'
import MyTable from '@/components/MyTable.vue'
import MyForm from '@/components/MyForm.vue'
import { getEmploymentList, createEmployment, updateEmployment, deleteEmployment, getSalaryStats, getEmploymentDurationStats, getClassEmploymentDurationStats } from '@/api/employment'
import { Plus } from '@element-plus/icons-vue'

// 搜索表单
const searchForm = reactive({
  student_id: '',
  company_name: ''
})

// 表格数据
const employmentList = ref([])
const loading = ref(false)
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(10)

// 对话框
const dialogVisible = ref(false)
const dialogTitle = ref('新增就业信息')

// 表单数据
const form = reactive({
  student_id: '',
  employment_open_date: '',
  offer_date: '',
  company_name: '',
  salary: ''
})

// 当前编辑的就业信息ID
const currentEditId = ref(null)

// 表单验证规则
const rules = {
  student_id: [
    { required: true, message: '请输入学生ID', trigger: 'blur' }
  ],
  company_name: [
    { required: true, message: '请输入公司名称', trigger: 'blur' }
  ],
  salary: [
    { required: true, message: '请输入薪资', trigger: 'blur' }
  ]
}

// 表单项目
const formItems = [
  { prop: 'student_id', label: '学生ID', type: 'input', placeholder: '请输入学生ID' },
  { prop: 'employment_open_date', label: '简历开放时间', type: 'datetime' },
  { prop: 'offer_date', label: 'Offer下发时间', type: 'datetime' },
  { prop: 'company_name', label: '公司名称', type: 'input', placeholder: '请输入公司名称' },
  { prop: 'salary', label: '薪资', type: 'number', min: 0, step: 1000 }
]

// 表格列
const columns = [
  { prop: 'id', label: 'ID', width: '80' },
  { prop: 'student_id', label: '学生ID', width: '120' },
  { prop: 'employment_open_date', label: '简历开放时间', width: '180' },
  { prop: 'offer_date', label: 'Offer下发时间', width: '180' },
  { prop: 'company_name', label: '公司名称' },
  { prop: 'salary', label: '薪资', width: '100' },
  { prop: 'create_time', label: '创建时间', width: '180' },
  { prop: 'update_time', label: '更新时间', width: '180' }
]

// 统计对话框
const statsDialogVisible = ref(false)
const statsDialogTitle = ref('统计结果')
const statsData = ref([])
const statsLoading = ref(false)
const statsColumns = ref([])

// 获取就业信息列表
const getEmploymentListData = async () => {
  loading.value = true
  try {
    const res = await getEmploymentList({ skip: (currentPage.value - 1) * pageSize.value, limit: pageSize.value })
    employmentList.value = res.data || []
    total.value = res.data?.length || 0
  } catch (error) {
    console.error('获取就业信息列表失败:', error)
  } finally {
    loading.value = false
  }
}

// 搜索就业信息
const handleSearch = async () => {
  loading.value = true
  try {
    // 过滤掉空值
    const filters = Object.fromEntries(
      Object.entries(searchForm).filter(([_, value]) => value !== '')
    )
    if (Object.keys(filters).length > 0) {
      // 这里简化处理，实际应该调用后端的搜索接口
      const res = await getEmploymentList()
      employmentList.value = res.data?.filter(item => {
        return Object.entries(filters).every(([key, value]) => {
          return item[key]?.includes(value)
        })
      }) || []
      total.value = employmentList.value.length
    } else {
      await getEmploymentListData()
    }
  } catch (error) {
    console.error('搜索就业信息失败:', error)
  } finally {
    loading.value = false
  }
}

// 重置搜索
const handleReset = () => {
  Object.keys(searchForm).forEach(key => {
    searchForm[key] = ''
  })
  getEmploymentListData()
}

// 分页处理
const handleSizeChange = (size) => {
  pageSize.value = size
  getEmploymentListData()
}

const handleCurrentChange = (current) => {
  currentPage.value = current
  getEmploymentListData()
}

// 新增就业信息
const handleAdd = () => {
  dialogTitle.value = '新增就业信息'
  // 重置表单
  Object.keys(form).forEach(key => {
    form[key] = ''
  })
  // 重置当前编辑的就业信息ID
  currentEditId.value = null
  dialogVisible.value = true
}

// 编辑就业信息
const handleEdit = (row) => {
  dialogTitle.value = '编辑就业信息'
  // 保存当前编辑的就业信息ID
  currentEditId.value = row.id
  // 填充表单
  Object.keys(form).forEach(key => {
    form[key] = row[key] || ''
  })
  dialogVisible.value = true
}

// 删除就业信息
const handleDelete = (row) => {
  ElMessageBox.confirm('确定要删除该就业信息吗？', '警告', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await deleteEmployment(row.id)
      ElMessage.success('删除成功')
      getEmploymentListData()
    } catch (error) {
      console.error('删除就业信息失败:', error)
      ElMessage.error('删除失败')
    }
  }).catch(() => {
    // 取消删除
  })
}

// 提交表单
const handleFormSubmit = async () => {
  try {
    if (dialogTitle.value === '新增就业信息') {
      await createEmployment(form)
      ElMessage.success('新增成功')
    } else {
      if (currentEditId.value) {
        await updateEmployment(currentEditId.value, form)
        ElMessage.success('更新成功')
      } else {
        ElMessage.error('编辑失败：未找到就业信息ID')
        return
      }
    }
    dialogVisible.value = false
    getEmploymentListData()
  } catch (error) {
    console.error('提交表单失败:', error)
    ElMessage.error('操作失败')
  }
}

// 薪资排名前5
const handleSalaryStats = async () => {
  statsLoading.value = true
  try {
    const res = await getSalaryStats()
    statsData.value = res.data || []
    statsColumns.value = [
      { prop: 'name', label: '姓名', width: '100' },
      { prop: 'class_id', label: '班级', width: '120' },
      { prop: 'offer_date', label: '就业时间', width: '180' },
      { prop: 'company_name', label: '就业公司' },
      { prop: 'salary', label: '薪资' }
    ]
    statsDialogTitle.value = '薪资排名前5'
    statsDialogVisible.value = true
  } catch (error) {
    console.error('获取薪资排名失败:', error)
  } finally {
    statsLoading.value = false
  }
}

// 就业时长统计
const handleDurationStats = async () => {
  statsLoading.value = true
  try {
    const res = await getEmploymentDurationStats()
    statsData.value = res.data || []
    statsColumns.value = [
      { prop: 'name', label: '姓名', width: '100' },
      { prop: 'class_id', label: '班级', width: '120' },
      { prop: 'duration', label: '就业时长（天）' }
    ]
    statsDialogTitle.value = '就业时长统计'
    statsDialogVisible.value = true
  } catch (error) {
    console.error('获取就业时长统计失败:', error)
  } finally {
    statsLoading.value = false
  }
}

// 班级平均就业时长
const handleClassDurationStats = async () => {
  statsLoading.value = true
  try {
    const res = await getClassEmploymentDurationStats()
    statsData.value = res.data || []
    statsColumns.value = [
      { prop: 'class_id', label: '班级ID', width: '120' },
      { prop: 'average_duration', label: '平均就业时长（天）' }
    ]
    statsDialogTitle.value = '班级平均就业时长'
    statsDialogVisible.value = true
  } catch (error) {
    console.error('获取班级平均就业时长失败:', error)
  } finally {
    statsLoading.value = false
  }
}

// 导入Element Plus组件
import { ElMessageBox, ElMessage } from 'element-plus'

onMounted(() => {
  getEmploymentListData()
})
</script>

<style scoped>
.employment-management {
  width: 100%;
}

.search-card {
  margin-bottom: 20px;
}

.search-form {
  margin-bottom: 10px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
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

    <!-- 统计结果展示 -->
    <div class="stats-container" style="margin-top: 20px;">
      <!-- 薪资排名图表 -->
      <el-card shadow="hover" v-if="salaryStatsData.length > 0">
        <template #header>
          <div class="card-header">
            <span>薪资排名前5</span>
          </div>
        </template>
        <div ref="salaryChart" class="chart-container"></div>
        <MyTable
          :data="salaryStatsData"
          :columns="salaryStatsColumns"
          :loading="salaryStatsLoading"
          :showPagination="false"
          style="margin-top: 20px;"
        />
      </el-card>
      <el-empty v-else-if="!salaryStatsLoading" description="暂无薪资排名数据" />
      <el-skeleton :rows="10" animated v-else />

      <!-- 就业时长统计图表 -->
      <el-card shadow="hover" style="margin-top: 20px;" v-if="durationStatsData.length > 0">
        <template #header>
          <div class="card-header">
            <span>就业时长统计</span>
          </div>
        </template>
        <div ref="durationChart" class="chart-container"></div>
        <MyTable
          :data="durationStatsData"
          :columns="durationStatsColumns"
          :loading="durationStatsLoading"
          :showPagination="false"
          style="margin-top: 20px;"
        />
      </el-card>
      <el-empty v-else-if="!durationStatsLoading" description="暂无就业时长统计数据" style="margin-top: 20px;" />
      <el-skeleton :rows="10" animated v-else style="margin-top: 20px;" />

      <!-- 班级平均就业时长图表 -->
      <el-card shadow="hover" style="margin-top: 20px;" v-if="classDurationStatsData.length > 0">
        <template #header>
          <div class="card-header">
            <span>班级平均就业时长</span>
          </div>
        </template>
        <div ref="classDurationChart" class="chart-container"></div>
        <MyTable
          :data="classDurationStatsData"
          :columns="classDurationStatsColumns"
          :loading="classDurationStatsLoading"
          :showPagination="false"
          style="margin-top: 20px;"
        />
      </el-card>
      <el-empty v-else-if="!classDurationStatsLoading" description="暂无班级平均就业时长数据" style="margin-top: 20px;" />
      <el-skeleton :rows="10" animated v-else style="margin-top: 20px;" />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, reactive, onUnmounted } from 'vue'
import MyTable from '@/components/MyTable.vue'
import MyForm from '@/components/MyForm.vue'
import { getEmploymentList, createEmployment, updateEmployment, deleteEmployment, getSalaryStats, getEmploymentDurationStats, getClassEmploymentDurationStats } from '@/api/employment'
import { Plus } from '@element-plus/icons-vue'
import * as echarts from 'echarts'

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

// 日期格式化函数
const formatDate = (dateStr) => {
  if (!dateStr) return ''
  // 处理带T的日期格式，例如：2026-06-01T09:00:00
  return dateStr.replace('T', ' ')
}

// 表格列
const columns = [
  { prop: 'id', label: 'ID', width: '80' },
  { prop: 'student_id', label: '学生ID', width: '120' },
  { 
    prop: 'employment_open_date', 
    label: '简历开放时间', 
    width: '180',
    formatter: (row) => formatDate(row.employment_open_date)
  },
  { 
    prop: 'offer_date', 
    label: 'Offer下发时间', 
    width: '180',
    formatter: (row) => formatDate(row.offer_date)
  },
  { 
    prop: 'create_time', 
    label: '创建时间', 
    width: '180',
    formatter: (row) => formatDate(row.create_time)
  },
  { 
    prop: 'update_time', 
    label: '更新时间', 
    width: '180',
    formatter: (row) => formatDate(row.update_time)
  },
  { prop: 'company_name', label: '公司名称' },
  { prop: 'salary', label: '薪资', width: '100' }
]

// 统计数据
const statsDialogVisible = ref(false)
const statsDialogTitle = ref('统计结果')
const statsData = ref([])
const statsLoading = ref(false)
const statsColumns = ref([])
const statsType = ref('')

// 自动加载的统计数据
const salaryStatsData = ref([])
const salaryStatsLoading = ref(false)
const salaryStatsColumns = ref([
  { prop: 'name', label: '姓名', width: '100' },
  { prop: 'class_name', label: '班级', width: '120' },
  { 
    prop: 'offer_date', 
    label: '就业时间', 
    width: '180',
    formatter: (row) => formatDate(row.offer_date)
  },
  { prop: 'company_name', label: '就业公司' },
  { prop: 'salary', label: '薪资' }
])

const durationStatsData = ref([])
const durationStatsLoading = ref(false)
const durationStatsColumns = ref([
  { prop: 'name', label: '姓名', width: '100' },
  { prop: 'class_name', label: '班级', width: '120' },
  { prop: 'duration_days', label: '就业时长（天）' }
])

const classDurationStatsData = ref([])
const classDurationStatsLoading = ref(false)
const classDurationStatsColumns = ref([
  { prop: 'class_name', label: '班级名称', width: '120' },
  { prop: 'average_duration_days', label: '平均就业时长（天）' },
  { prop: 'total_students', label: '就业学生数' }
])

// 图表引用
const salaryChart = ref(null)
const durationChart = ref(null)
const classDurationChart = ref(null)

// 图表实例
let salaryChartInstance = null
let durationChartInstance = null
let classDurationChartInstance = null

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
      { prop: 'class_name', label: '班级', width: '120' },
      { 
        prop: 'offer_date', 
        label: '就业时间', 
        width: '180',
        formatter: (row) => formatDate(row.offer_date)
      },
      { prop: 'company_name', label: '就业公司' },
      { prop: 'salary', label: '薪资' }
    ]
    statsDialogTitle.value = '薪资排名前5'
    statsType.value = 'salary'
    statsDialogVisible.value = true
    
    // 延迟一下，等对话框渲染完成
    setTimeout(() => {
      initSalaryChart()
    }, 100)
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
      { prop: 'class_name', label: '班级', width: '120' },
      { prop: 'duration_days', label: '就业时长（天）' }
    ]
    statsDialogTitle.value = '就业时长统计'
    statsType.value = 'duration'
    statsDialogVisible.value = true
    
    // 延迟一下，等对话框渲染完成
    setTimeout(() => {
      initDurationChart()
    }, 100)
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
      { prop: 'class_name', label: '班级名称', width: '120' },
      { prop: 'average_duration_days', label: '平均就业时长（天）' },
      { prop: 'total_students', label: '就业学生数' }
    ]
    statsDialogTitle.value = '班级平均就业时长'
    statsType.value = 'classDuration'
    statsDialogVisible.value = true
    
    // 延迟一下，等对话框渲染完成
    setTimeout(() => {
      initClassDurationChart()
    }, 100)
  } catch (error) {
    console.error('获取班级平均就业时长失败:', error)
  } finally {
    statsLoading.value = false
  }
}

// 初始化薪资排名图表
const initSalaryChart = () => {
  if (salaryChart.value) {
    // 销毁旧实例
    if (salaryChartInstance) {
      salaryChartInstance.dispose()
    }
    
    salaryChartInstance = echarts.init(salaryChart.value)
    
    // 准备数据
    const names = salaryStatsData.value.map(item => item.name)
    const salaries = salaryStatsData.value.map(item => item.salary)
    
    salaryChartInstance.setOption({
      tooltip: {
        trigger: 'axis',
        axisPointer: {
          type: 'shadow'
        }
      },
      grid: {
        left: '3%',
        right: '4%',
        bottom: '3%',
        containLabel: true
      },
      xAxis: {
        type: 'category',
        data: names,
        axisLabel: {
          interval: 0,
          rotate: 30
        }
      },
      yAxis: {
        type: 'value',
        name: '薪资'
      },
      series: [{
        data: salaries,
        type: 'bar',
        itemStyle: {
          color: '#1890ff'
        },
        label: {
          show: true,
          position: 'top'
        }
      }]
    })
  }
}

// 初始化就业时长图表
const initDurationChart = () => {
  if (durationChart.value) {
    // 销毁旧实例
    if (durationChartInstance) {
      durationChartInstance.dispose()
    }
    
    durationChartInstance = echarts.init(durationChart.value)
    
    // 准备数据
    const names = durationStatsData.value.map(item => item.name)
    const durations = durationStatsData.value.map(item => item.duration_days)
    
    durationChartInstance.setOption({
      tooltip: {
        trigger: 'axis',
        axisPointer: {
          type: 'shadow'
        }
      },
      grid: {
        left: '3%',
        right: '4%',
        bottom: '3%',
        containLabel: true
      },
      xAxis: {
        type: 'category',
        data: names,
        axisLabel: {
          interval: 0,
          rotate: 30
        }
      },
      yAxis: {
        type: 'value',
        name: '就业时长（天）'
      },
      series: [{
        data: durations,
        type: 'bar',
        itemStyle: {
          color: '#52c41a'
        },
        label: {
          show: true,
          position: 'top'
        }
      }]
    })
  }
}

// 初始化班级平均就业时长图表
const initClassDurationChart = () => {
  if (classDurationChart.value) {
    // 销毁旧实例
    if (classDurationChartInstance) {
      classDurationChartInstance.dispose()
    }
    
    classDurationChartInstance = echarts.init(classDurationChart.value)
    
    // 准备数据
    const classNames = classDurationStatsData.value.map(item => item.class_name)
    const averageDurations = classDurationStatsData.value.map(item => item.average_duration_days)
    
    classDurationChartInstance.setOption({
      tooltip: {
        trigger: 'axis',
        axisPointer: {
          type: 'shadow'
        }
      },
      grid: {
        left: '3%',
        right: '4%',
        bottom: '3%',
        containLabel: true
      },
      xAxis: {
        type: 'category',
        data: classNames,
        axisLabel: {
          interval: 0,
          rotate: 30
        }
      },
      yAxis: {
        type: 'value',
        name: '平均就业时长（天）'
      },
      series: [{
        data: averageDurations,
        type: 'bar',
        itemStyle: {
          color: '#faad14'
        },
        label: {
          show: true,
          position: 'top'
        }
      }]
    })
  }
}

// 自动加载薪资排名数据
const loadSalaryStats = async () => {
  salaryStatsLoading.value = true
  try {
    const res = await getSalaryStats()
    salaryStatsData.value = res.data || []
    
    // 延迟一下，等DOM渲染完成
    setTimeout(() => {
      initSalaryChart()
    }, 100)
  } catch (error) {
    console.error('获取薪资排名失败:', error)
    ElMessage.error('获取薪资排名数据失败')
  } finally {
    salaryStatsLoading.value = false
  }
}

// 自动加载就业时长统计数据
const loadDurationStats = async () => {
  durationStatsLoading.value = true
  try {
    const res = await getEmploymentDurationStats()
    durationStatsData.value = res.data || []
    
    // 延迟一下，等DOM渲染完成
    setTimeout(() => {
      initDurationChart()
    }, 100)
  } catch (error) {
    console.error('获取就业时长统计失败:', error)
    ElMessage.error('获取就业时长统计数据失败')
  } finally {
    durationStatsLoading.value = false
  }
}

// 自动加载班级平均就业时长数据
const loadClassDurationStats = async () => {
  classDurationStatsLoading.value = true
  try {
    const res = await getClassEmploymentDurationStats()
    classDurationStatsData.value = res.data || []
    
    // 延迟一下，等DOM渲染完成
    setTimeout(() => {
      initClassDurationChart()
    }, 100)
  } catch (error) {
    console.error('获取班级平均就业时长失败:', error)
    ElMessage.error('获取班级平均就业时长数据失败')
  } finally {
    classDurationStatsLoading.value = false
  }
}

// 窗口大小变化时调整图表
const handleResize = () => {
  salaryChartInstance?.resize()
  durationChartInstance?.resize()
  classDurationChartInstance?.resize()
}

// 导入Element Plus组件
import { ElMessageBox, ElMessage } from 'element-plus'

onMounted(() => {
  getEmploymentListData()
  
  // 自动加载统计数据
  loadSalaryStats()
  loadDurationStats()
  loadClassDurationStats()
  
  // 监听窗口大小变化
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  // 销毁图表实例
  salaryChartInstance?.dispose()
  durationChartInstance?.dispose()
  classDurationChartInstance?.dispose()
  
  // 移除事件监听器
  window.removeEventListener('resize', handleResize)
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

.chart-container {
  width: 100%;
  height: 400px;
}
</style>
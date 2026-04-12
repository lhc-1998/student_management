<template>
  <div class="score-management">
    <el-card shadow="hover" class="search-card">
      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="学生ID">
          <el-input v-model="searchForm.student_id" placeholder="请输入学生ID" />
        </el-form-item>
        <el-form-item label="课程ID">
          <el-input v-model="searchForm.course_id" placeholder="请输入课程ID" />
        </el-form-item>
        <el-form-item label="考核序次">
          <el-input v-model="searchForm.exam_sequence" placeholder="请输入考核序次" />
        </el-form-item>
        <el-form-item label="成绩区间">
          <el-input v-model="searchForm.min_score" placeholder="最低分" style="width: 80px; margin-right: 10px" />
          <span>-</span>
          <el-input v-model="searchForm.max_score" placeholder="最高分" style="width: 80px; margin-left: 10px" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">查询</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
      <el-button type="primary" @click="handleAdd" style="margin-top: 10px;">
        <el-icon><Plus /></el-icon> 新增成绩
      </el-button>
    </el-card>

    <MyTable
      :data="scores"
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
          <span>成绩统计</span>
        </div>
      </template>
      <el-row :gutter="20">
        <el-col :span="8">
          <el-button type="primary" @click="handleAbove80">80分以上学生</el-button>
        </el-col>
        <el-col :span="8">
          <el-button type="primary" @click="handleBelow60">两次以上不及格学生</el-button>
        </el-col>
        <el-col :span="8">
          <el-button type="primary" @click="handleClassAverage">班级平均分</el-button>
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
import { getScores, createScore, updateScore, deleteScore, getStudentScores, getScoresAbove80, getScoresBelow60, getClassAverageScores } from '@/api/score'
import { Plus } from '@element-plus/icons-vue'

// 搜索表单
const searchForm = reactive({
  student_id: '',
  course_id: '',
  exam_sequence: '',
  min_score: '',
  max_score: ''
})

// 表格数据
const scores = ref([])
const loading = ref(false)
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(10)

// 对话框
const dialogVisible = ref(false)
const dialogTitle = ref('新增成绩')

// 表单数据
const form = reactive({
  student_id: '',
  course_id: '',
  exam_sequence: '',
  score: ''
})

// 表单验证规则
const rules = {
  student_id: [
    { required: true, message: '请输入学生ID', trigger: 'blur' }
  ],
  course_id: [
    { required: true, message: '请输入课程ID', trigger: 'blur' }
  ],
  score: [
    { required: true, message: '请输入成绩', trigger: 'blur' }
  ]
}

// 表单项目
const formItems = [
  { prop: 'student_id', label: '学生ID', type: 'input', placeholder: '请输入学生ID' },
  { prop: 'course_id', label: '课程ID', type: 'input', placeholder: '请输入课程ID' },
  { prop: 'exam_sequence', label: '考核序次', type: 'input', placeholder: '请输入考核序次' },
  { prop: 'score', label: '成绩', type: 'number', min: 0, max: 100, step: 0.5 }
]

// 表格列
const columns = [
  { prop: 'id', label: 'ID', width: '80' },
  { prop: 'student_id', label: '学生ID', width: '120' },
  { prop: 'course_id', label: '课程ID', width: '120' },
  { prop: 'exam_sequence', label: '考核序次', width: '120' },
  { prop: 'score', label: '成绩', width: '80' },
  { prop: 'create_time', label: '创建时间', width: '180' },
  { prop: 'update_time', label: '更新时间', width: '180' }
]

// 统计对话框
const statsDialogVisible = ref(false)
const statsDialogTitle = ref('统计结果')
const statsData = ref([])
const statsLoading = ref(false)
const statsColumns = ref([])

// 获取成绩列表
const getScoreList = async () => {
  loading.value = true
  try {
    const res = await getScores({ skip: (currentPage.value - 1) * pageSize.value, limit: pageSize.value })
    scores.value = res.data || []
    total.value = res.data?.length || 0
  } catch (error) {
    console.error('获取成绩列表失败:', error)
  } finally {
    loading.value = false
  }
}

// 搜索成绩
const handleSearch = async () => {
  loading.value = true
  try {
    // 这里简化处理，实际应该调用后端的搜索接口
    const res = await getScores()
    scores.value = res.data?.filter(item => {
      let match = true
      if (searchForm.student_id) {
        match = match && item.student_id === searchForm.student_id
      }
      if (searchForm.course_id) {
        match = match && item.course_id === searchForm.course_id
      }
      if (searchForm.exam_sequence) {
        match = match && item.exam_sequence === searchForm.exam_sequence
      }
      if (searchForm.min_score) {
        match = match && item.score >= Number(searchForm.min_score)
      }
      if (searchForm.max_score) {
        match = match && item.score <= Number(searchForm.max_score)
      }
      return match
    }) || []
    total.value = scores.value.length
  } catch (error) {
    console.error('搜索成绩失败:', error)
  } finally {
    loading.value = false
  }
}

// 重置搜索
const handleReset = () => {
  Object.keys(searchForm).forEach(key => {
    searchForm[key] = ''
  })
  getScoreList()
}

// 分页处理
const handleSizeChange = (size) => {
  pageSize.value = size
  getScoreList()
}

const handleCurrentChange = (current) => {
  currentPage.value = current
  getScoreList()
}

// 新增成绩
const handleAdd = () => {
  dialogTitle.value = '新增成绩'
  // 重置表单
  Object.keys(form).forEach(key => {
    form[key] = ''
  })
  dialogVisible.value = true
}

// 编辑成绩
const handleEdit = (row) => {
  dialogTitle.value = '编辑成绩'
  // 填充表单
  Object.keys(form).forEach(key => {
    form[key] = row[key] || ''
  })
  dialogVisible.value = true
}

// 删除成绩
const handleDelete = (row) => {
  ElMessageBox.confirm('确定要删除该成绩吗？', '警告', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await deleteScore(row.id)
      ElMessage.success('删除成功')
      getScoreList()
    } catch (error) {
      console.error('删除成绩失败:', error)
      ElMessage.error('删除失败')
    }
  }).catch(() => {
    // 取消删除
  })
}

// 提交表单
const handleFormSubmit = async () => {
  try {
    if (dialogTitle.value === '新增成绩') {
      await createScore(form)
      ElMessage.success('新增成功')
    } else {
      // 查找当前编辑的成绩ID
      const currentScore = scores.value.find(item => 
        item.student_id === form.student_id && item.course_id === form.course_id
      )
      if (currentScore) {
        await updateScore(currentScore.id, form)
        ElMessage.success('更新成功')
      }
    }
    dialogVisible.value = false
    getScoreList()
  } catch (error) {
    console.error('提交表单失败:', error)
    ElMessage.error('操作失败')
  }
}

// 80分以上学生
const handleAbove80 = async () => {
  statsLoading.value = true
  try {
    const res = await getScoresAbove80()
    statsData.value = res.data || []
    statsColumns.value = [
      { prop: 'student_id', label: '学生ID', width: '120' },
      { prop: 'name', label: '姓名', width: '100' },
      { prop: 'score', label: '成绩' }
    ]
    statsDialogTitle.value = '80分以上学生'
    statsDialogVisible.value = true
  } catch (error) {
    console.error('获取80分以上学生失败:', error)
  } finally {
    statsLoading.value = false
  }
}

// 两次以上不及格学生
const handleBelow60 = async () => {
  statsLoading.value = true
  try {
    const res = await getScoresBelow60()
    statsData.value = res.data || []
    statsColumns.value = [
      { prop: 'name', label: '姓名', width: '100' },
      { prop: 'class_id', label: '班级', width: '120' },
      { prop: 'score', label: '不及格成绩' }
    ]
    statsDialogTitle.value = '两次以上不及格学生'
    statsDialogVisible.value = true
  } catch (error) {
    console.error('获取两次以上不及格学生失败:', error)
  } finally {
    statsLoading.value = false
  }
}

// 班级平均分
const handleClassAverage = async () => {
  statsLoading.value = true
  try {
    const res = await getClassAverageScores()
    statsData.value = res.data || []
    statsColumns.value = [
      { prop: 'class_id', label: '班级ID', width: '120' },
      { prop: 'exam_sequence', label: '考核序次', width: '120' },
      { prop: 'average_score', label: '平均分' }
    ]
    statsDialogTitle.value = '班级平均分'
    statsDialogVisible.value = true
  } catch (error) {
    console.error('获取班级平均分失败:', error)
  } finally {
    statsLoading.value = false
  }
}

// 导入Element Plus组件
import { ElMessageBox, ElMessage } from 'element-plus'

onMounted(() => {
  getScoreList()
})
</script>

<style scoped>
.score-management {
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
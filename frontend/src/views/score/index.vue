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
      
      <!-- 统计功能按钮 -->
      <div style="margin-top: 15px; display: flex; gap: 10px; flex-wrap: wrap;">
        <el-button type="primary" @click="handleHighScoreStudents">高分学生</el-button>
        <el-button type="primary" @click="handleLowScoreStudents">低分学生</el-button>
        <el-button type="primary" @click="handleAllHighScoreStudents">所有考试高分学生</el-button>
        <el-button type="primary" @click="handleClassAverage">班级平均分</el-button>
        <el-button type="primary" @click="handleClassExamAverage">班级考试平均分</el-button>
        <el-button type="primary" @click="handleStudentExamCount">学生考试次数</el-button>
        <el-button type="primary" @click="exportStatsData">导出数据</el-button>
      </div>
    </el-card>

    <!-- 统计仪表盘 -->
    <el-row :gutter="20" style="margin-bottom: 20px;">
      <el-col :span="8">
        <el-card shadow="hover" class="stats-card">
          <template #header>
            <div class="card-header">
              <span>成绩分布</span>
              <el-button type="primary" size="small" @click="handleScoreDistribution">详情</el-button>
            </div>
          </template>
          <div ref="scoreDistributionChart" class="chart-container"></div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="hover" class="stats-card">
          <template #header>
            <div class="card-header">
              <span>班级平均分</span>
              <el-button type="primary" size="small" @click="handleClassAverage">详情</el-button>
            </div>
          </template>
          <div ref="classAverageChart" class="chart-container"></div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="hover" class="stats-card">
          <template #header>
            <div class="card-header">
              <span>考试通过率</span>
              <el-button type="primary" size="small" @click="handlePassRate">详情</el-button>
            </div>
          </template>
          <div ref="passRateChart" class="chart-container"></div>
        </el-card>
      </el-col>
    </el-row>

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

    <!-- 统计结果对话框 -->
    <el-dialog
      v-model="statsDialogVisible"
      :title="statsDialogTitle"
      width="800px"
    >
      <div v-if="statsType === 'scoreDistribution'">
        <div ref="scoreDistributionDetailChart" class="chart-container detail"></div>
        <el-button type="primary" style="margin-top: 20px;" @click="exportStatsData">
          导出数据
        </el-button>
      </div>
      <div v-else-if="statsType === 'classAverage'">
        <div ref="classAverageDetailChart" class="chart-container detail"></div>
        <el-button type="primary" style="margin-top: 20px;" @click="exportStatsData">
          导出数据
        </el-button>
      </div>
      <div v-else-if="statsType === 'passRate'">
        <div ref="passRateDetailChart" class="chart-container detail"></div>
        <el-button type="primary" style="margin-top: 20px;" @click="exportStatsData">
          导出数据
        </el-button>
      </div>
      <MyTable
        v-else
        :data="statsData"
        :columns="statsColumns"
        :loading="statsLoading"
        :showPagination="false"
      />
    </el-dialog>

    <!-- 班级考试平均分查询对话框 -->
    <el-dialog
      v-model="classExamAverageDialogVisible"
      title="班级考试平均分查询"
      width="500px"
    >
      <el-form :model="classExamAverageForm" label-width="120px">
        <el-form-item label="班级ID">
          <el-input v-model="classExamAverageForm.class_id" placeholder="请输入班级ID" />
        </el-form-item>
        <el-form-item label="考试序次">
          <el-input v-model="classExamAverageForm.exam_sequence" placeholder="请输入考试序次" />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="classExamAverageDialogVisible = false">取消</el-button>
          <el-button type="primary" @click="handleClassExamAverageSubmit">查询</el-button>
        </span>
      </template>
    </el-dialog>

    <!-- 学生考试次数查询对话框 -->
    <el-dialog
      v-model="studentExamCountDialogVisible"
      title="学生考试次数查询"
      width="500px"
    >
      <el-form :model="studentExamCountForm" label-width="120px">
        <el-form-item label="学生ID">
          <el-input v-model="studentExamCountForm.student_id" placeholder="请输入学生ID" />
        </el-form-item>
        <el-form-item label="最低分数">
          <el-input v-model="studentExamCountForm.min_score" placeholder="请输入最低分数" type="number" />
        </el-form-item>
        <el-form-item label="最高分数">
          <el-input v-model="studentExamCountForm.max_score" placeholder="请输入最高分数" type="number" />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="studentExamCountDialogVisible = false">取消</el-button>
          <el-button type="primary" @click="handleStudentExamCountSubmit">查询</el-button>
        </span>
      </template>
    </el-dialog>

    <!-- 高分学生查询对话框 -->
    <el-dialog
      v-model="highScoreDialogVisible"
      title="高分学生查询"
      width="500px"
    >
      <el-form :model="highScoreForm" label-width="120px">
        <el-form-item label="分数阈值">
          <el-input v-model="highScoreForm.score_threshold" placeholder="请输入分数阈值" type="number" />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="highScoreDialogVisible = false">取消</el-button>
          <el-button type="primary" @click="handleHighScoreSubmit">查询</el-button>
        </span>
      </template>
    </el-dialog>

    <!-- 低分学生查询对话框 -->
    <el-dialog
      v-model="lowScoreDialogVisible"
      title="低分学生查询"
      width="500px"
    >
      <el-form :model="lowScoreForm" label-width="120px">
        <el-form-item label="分数阈值">
          <el-input v-model="lowScoreForm.score_threshold" placeholder="请输入分数阈值" type="number" />
        </el-form-item>
        <el-form-item label="不及格次数">
          <el-input v-model="lowScoreForm.fail_count" placeholder="请输入不及格次数" type="number" />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="lowScoreDialogVisible = false">取消</el-button>
          <el-button type="primary" @click="handleLowScoreSubmit">查询</el-button>
        </span>
      </template>
    </el-dialog>

    <!-- 所有考试高分学生查询对话框 -->
    <el-dialog
      v-model="allHighScoreDialogVisible"
      title="所有考试高分学生查询"
      width="500px"
    >
      <el-form :model="allHighScoreForm" label-width="120px">
        <el-form-item label="分数阈值">
          <el-input v-model="allHighScoreForm.score_threshold" placeholder="请输入分数阈值" type="number" />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="allHighScoreDialogVisible = false">取消</el-button>
          <el-button type="primary" @click="handleAllHighScoreSubmit">查询</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, reactive, onUnmounted } from 'vue'
import MyTable from '@/components/MyTable.vue'
import MyForm from '@/components/MyForm.vue'
import { getScores, createScore, updateScore, deleteScore, getStudentScores, getScoresAbove80, getScoresBelow60, getClassAverageScores, getClassAverageScore, getStudentExamCount, getStudentsAboveThreshold } from '@/api/score'
import { Plus } from '@element-plus/icons-vue'
import * as echarts from 'echarts'
import { ElMessageBox, ElMessage } from 'element-plus'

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
  { prop: 'score', label: '成绩', width: '80' }
]

// 统计对话框
const statsDialogVisible = ref(false)
const statsDialogTitle = ref('统计结果')
const statsData = ref([])
const statsLoading = ref(false)
const statsColumns = ref([])
const statsType = ref('')

// 图表引用
const scoreDistributionChart = ref(null)
const classAverageChart = ref(null)
const passRateChart = ref(null)
const scoreDistributionDetailChart = ref(null)
const classAverageDetailChart = ref(null)
const passRateDetailChart = ref(null)

// 图表实例
let scoreDistributionChartInstance = null
let classAverageChartInstance = null
let passRateChartInstance = null
let scoreDistributionDetailChartInstance = null
let classAverageDetailChartInstance = null
let passRateDetailChartInstance = null

// 班级考试平均分查询对话框
const classExamAverageDialogVisible = ref(false)
const classExamAverageForm = reactive({
  class_id: '',
  exam_sequence: ''
})

// 学生考试次数查询对话框
const studentExamCountDialogVisible = ref(false)
const studentExamCountForm = reactive({
  student_id: '',
  min_score: '',
  max_score: ''
})

// 高分学生查询对话框
const highScoreDialogVisible = ref(false)
const highScoreForm = reactive({
  score_threshold: 80
})

// 低分学生查询对话框
const lowScoreDialogVisible = ref(false)
const lowScoreForm = reactive({
  score_threshold: 60,
  fail_count: 2
})

// 高分学生查询对话框（所有考试都达到阈值）
const allHighScoreDialogVisible = ref(false)
const allHighScoreForm = reactive({
  score_threshold: 90
})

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

// 班级考试平均分查询
const handleClassExamAverage = () => {
  // 重置表单
  classExamAverageForm.class_id = ''
  classExamAverageForm.exam_sequence = ''
  classExamAverageDialogVisible.value = true
}

// 提交班级考试平均分查询
const handleClassExamAverageSubmit = async () => {
  if (!classExamAverageForm.class_id || !classExamAverageForm.exam_sequence) {
    ElMessage.error('请输入班级ID和考试序次')
    return
  }
  
  statsLoading.value = true
  try {
    const res = await getClassAverageScore(
      classExamAverageForm.class_id,
      classExamAverageForm.exam_sequence
    )
    statsData.value = [res.data] || []
    statsColumns.value = [
      { prop: 'class_id', label: '班级ID', width: '120' },
      { prop: 'exam_sequence', label: '考试序次', width: '120' },
      { prop: 'average_score', label: '平均分' }
    ]
    statsDialogTitle.value = '班级考试平均分'
    statsDialogVisible.value = true
    classExamAverageDialogVisible.value = false
  } catch (error) {
    console.error('获取班级考试平均分失败:', error)
  } finally {
    statsLoading.value = false
  }
}

// 学生考试次数查询
const handleStudentExamCount = () => {
  // 重置表单
  studentExamCountForm.student_id = ''
  studentExamCountForm.min_score = ''
  studentExamCountForm.max_score = ''
  studentExamCountDialogVisible.value = true
}

// 提交学生考试次数查询
const handleStudentExamCountSubmit = async () => {
  if (!studentExamCountForm.student_id) {
    ElMessage.error('请输入学生ID')
    return
  }
  
  statsLoading.value = true
  try {
    const res = await getStudentExamCount(
      studentExamCountForm.student_id,
      studentExamCountForm.min_score || undefined,
      studentExamCountForm.max_score || undefined
    )
    statsData.value = res.data.exams || []
    statsColumns.value = [
      { prop: 'id', label: 'ID', width: '80' },
      { prop: 'course_id', label: '课程ID', width: '120' },
      { prop: 'exam_sequence', label: '考试序次', width: '120' },
      { prop: 'score', label: '成绩', width: '80' },
      { prop: 'create_time', label: '创建时间', width: '180' }
    ]
    statsDialogTitle.value = `学生考试次数：${res.data.total_exams}次`
    statsDialogVisible.value = true
    studentExamCountDialogVisible.value = false
  } catch (error) {
    console.error('获取学生考试次数失败:', error)
  } finally {
    statsLoading.value = false
  }
}

// 高分学生查询
const handleHighScoreStudents = () => {
  highScoreDialogVisible.value = true
}

// 所有考试高分学生查询
const handleAllHighScoreStudents = () => {
  allHighScoreDialogVisible.value = true
}

// 提交高分学生查询
const handleHighScoreSubmit = async () => {
  if (!highScoreForm.score_threshold) {
    ElMessage.error('请输入分数阈值')
    return
  }
  
  statsLoading.value = true
  try {
    // 获取所有成绩
    const res = await getScores()
    const allScores = res.data || []
    
    // 按学生ID分组
    const studentScores = {}
    allScores.forEach(item => {
      if (!studentScores[item.student_id]) {
        studentScores[item.student_id] = []
      }
      studentScores[item.student_id].push(item)
    })
    
    // 筛选出每次考试成绩都在阈值以上的学生
    const highScoreStudents = []
    for (const [student_id, scores] of Object.entries(studentScores)) {
      const allAboveThreshold = scores.every(item => item.score >= highScoreForm.score_threshold)
      if (allAboveThreshold) {
        scores.forEach(item => {
          highScoreStudents.push({
            student_id: item.student_id,
            score: item.score,
            course_id: item.course_id,
            exam_sequence: item.exam_sequence
          })
        })
      }
    }
    
    statsData.value = highScoreStudents
    statsColumns.value = [
      { prop: 'student_id', label: '学生ID', width: '120' },
      { prop: 'course_id', label: '课程ID', width: '120' },
      { prop: 'exam_sequence', label: '考试序次', width: '120' },
      { prop: 'score', label: '成绩', width: '80' }
    ]
    statsDialogTitle.value = `${highScoreForm.score_threshold}分以上学生`
    statsDialogVisible.value = true
    highScoreDialogVisible.value = false
  } catch (error) {
    console.error('获取高分学生失败:', error)
  } finally {
    statsLoading.value = false
  }
}

// 低分学生查询
const handleLowScoreStudents = () => {
  lowScoreDialogVisible.value = true
}

// 提交低分学生查询
const handleLowScoreSubmit = async () => {
  if (!lowScoreForm.score_threshold || !lowScoreForm.fail_count) {
    ElMessage.error('请输入分数阈值和不及格次数')
    return
  }
  
  statsLoading.value = true
  try {
    // 获取所有成绩
    const res = await getScores()
    const allScores = res.data || []
    
    // 按学生ID分组
    const studentScores = {}
    allScores.forEach(item => {
      if (!studentScores[item.student_id]) {
        studentScores[item.student_id] = []
      }
      studentScores[item.student_id].push(item)
    })
    
    // 筛选出有指定次数以上不及格的学生
    const lowScoreStudents = []
    for (const [student_id, scores] of Object.entries(studentScores)) {
      const failScores = scores.filter(item => item.score < lowScoreForm.score_threshold)
      if (failScores.length >= lowScoreForm.fail_count) {
        failScores.forEach(item => {
          lowScoreStudents.push({
            student_id: item.student_id,
            score: item.score,
            course_id: item.course_id,
            exam_sequence: item.exam_sequence
          })
        })
      }
    }
    
    statsData.value = lowScoreStudents
    statsColumns.value = [
      { prop: 'student_id', label: '学生ID', width: '120' },
      { prop: 'course_id', label: '课程ID', width: '120' },
      { prop: 'exam_sequence', label: '考试序次', width: '120' },
      { prop: 'score', label: '成绩', width: '80' }
    ]
    statsDialogTitle.value = `不及格${lowScoreForm.fail_count}次以上学生`
    statsDialogVisible.value = true
    lowScoreDialogVisible.value = false
  } catch (error) {
    console.error('获取低分学生失败:', error)
  } finally {
    statsLoading.value = false
  }
}

// 提交所有考试高分学生查询
const handleAllHighScoreSubmit = async () => {
  if (!allHighScoreForm.score_threshold) {
    ElMessage.error('请输入分数阈值')
    return
  }
  
  statsLoading.value = true
  try {
    const res = await getStudentsAboveThreshold(allHighScoreForm.score_threshold)
    const allHighScoreStudents = res.data || []
    
    // 转换数据格式，便于表格显示
    const displayData = []
    allHighScoreStudents.forEach(student => {
      student.exams.forEach(exam => {
        displayData.push({
          student_id: student.student_id,
          name: student.name,
          class_id: student.class_id,
          course_id: exam.course_id,
          exam_sequence: exam.exam_sequence,
          score: exam.score
        })
      })
    })
    
    statsData.value = displayData
    statsColumns.value = [
      { prop: 'student_id', label: '学生ID', width: '120' },
      { prop: 'name', label: '姓名', width: '100' },
      { prop: 'class_id', label: '班级', width: '100' },
      { prop: 'score', label: '成绩', width: '80' },
      { prop: 'course_id', label: '课程ID', width: '120' },
      { prop: 'exam_sequence', label: '考试序次', width: '120' }
    ]
    statsDialogTitle.value = `所有考试成绩均达到${allHighScoreForm.score_threshold}分以上的学生`
    statsDialogVisible.value = true
    allHighScoreDialogVisible.value = false
  } catch (error) {
    console.error('获取所有考试高分学生失败:', error)
  } finally {
    statsLoading.value = false
  }
}

// 初始化成绩分布图表
const initScoreDistributionChart = async () => {
  try {
    const res = await getScores()
    const allScores = res.data || []
    
    // 统计分数分布
    const scoreRanges = {
      '0-59': 0,
      '60-69': 0,
      '70-79': 0,
      '80-89': 0,
      '90-100': 0
    }
    
    allScores.forEach(score => {
      if (score.score < 60) {
        scoreRanges['0-59']++
      } else if (score.score < 70) {
        scoreRanges['60-69']++
      } else if (score.score < 80) {
        scoreRanges['70-79']++
      } else if (score.score < 90) {
        scoreRanges['80-89']++
      } else {
        scoreRanges['90-100']++
      }
    })
    
    // 确保图表容器渲染完成
    setTimeout(() => {
      if (scoreDistributionChart.value) {
        scoreDistributionChartInstance = echarts.init(scoreDistributionChart.value)
        scoreDistributionChartInstance.setOption({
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
            data: Object.keys(scoreRanges),
            axisLabel: {
              interval: 0,
              rotate: 30
            }
          },
          yAxis: {
            type: 'value'
          },
          series: [{
            data: Object.values(scoreRanges),
            type: 'bar',
            itemStyle: {
              color: function(params) {
                const colors = ['#ff4d4f', '#faad14', '#13c2c2', '#52c41a', '#1890ff']
                return colors[params.dataIndex]
              }
            }
          }]
        })
      }
    }, 100)
  } catch (error) {
    console.error('初始化成绩分布图表失败:', error)
  }
}

// 初始化班级平均分图表
const initClassAverageChart = async () => {
  try {
    const res = await getClassAverageScores()
    const classAverages = res.data || []
    
    // 按考试分组
    const examGroups = {}
    classAverages.forEach(item => {
      if (!examGroups[item.exam_sequence]) {
        examGroups[item.exam_sequence] = {}
      }
      examGroups[item.exam_sequence][item.class_id] = item.average_score
    })
    
    // 准备图表数据
    const examSequences = Object.keys(examGroups).sort()
    const classIds = [...new Set(classAverages.map(item => item.class_id))].sort()
    
    // 构建系列数据
    const series = classIds.map((classId, index) => {
      const colors = ['#1890ff', '#52c41a', '#faad14', '#ff4d4f', '#722ed1']
      return {
        name: classId,
        type: 'line',
        smooth: true,
        data: examSequences.map(examSeq => {
          return examGroups[examSeq][classId] || 0
        }),
        itemStyle: {
          color: colors[index % colors.length]
        }
      }
    })
    
    // 确保图表容器渲染完成
    setTimeout(() => {
      if (classAverageChart.value) {
        classAverageChartInstance = echarts.init(classAverageChart.value)
        classAverageChartInstance.setOption({
          tooltip: {
            trigger: 'axis',
            axisPointer: {
              type: 'cross'
            }
          },
          legend: {
            data: classIds
          },
          grid: {
            left: '3%',
            right: '4%',
            bottom: '3%',
            containLabel: true
          },
          xAxis: {
            type: 'category',
            data: examSequences,
            axisLabel: {
              interval: 0,
              rotate: 30
            }
          },
          yAxis: {
            type: 'value',
            min: 0,
            max: 100
          },
          series: series
        })
      }
    }, 100)
  } catch (error) {
    console.error('初始化班级平均分图表失败:', error)
  }
}

// 初始化考试通过率图表
const initPassRateChart = async () => {
  try {
    const res = await getScores()
    const allScores = res.data || []
    
    // 按考试序次统计通过率
    const examPassRates = {}
    allScores.forEach(score => {
      if (!examPassRates[score.exam_sequence]) {
        examPassRates[score.exam_sequence] = { total: 0, pass: 0 }
      }
      examPassRates[score.exam_sequence].total++
      if (score.score >= 60) {
        examPassRates[score.exam_sequence].pass++
      }
    })
    
    const examSequences = Object.keys(examPassRates)
    const passRates = examSequences.map(seq => {
      const data = examPassRates[seq]
      return (data.pass / data.total) * 100
    })
    
    if (passRateChart.value) {
      passRateChartInstance = echarts.init(passRateChart.value)
      passRateChartInstance.setOption({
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
          data: examSequences,
          axisLabel: {
            interval: 0
          }
        },
        yAxis: {
          type: 'value',
          min: 0,
          max: 100,
          axisLabel: {
            formatter: '{value}%'
          }
        },
        series: [{
          data: passRates,
          type: 'line',
          smooth: true,
          itemStyle: {
            color: '#52c41a'
          },
          areaStyle: {
            color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              { offset: 0, color: 'rgba(82, 196, 26, 0.3)' },
              { offset: 1, color: 'rgba(82, 196, 26, 0.1)' }
            ])
          }
        }]
      })
    }
  } catch (error) {
    console.error('初始化考试通过率图表失败:', error)
  }
}

// 成绩分布详情
const handleScoreDistribution = async () => {
  statsType.value = 'scoreDistribution'
  statsDialogTitle.value = '成绩分布详情'
  statsDialogVisible.value = true
  
  // 延迟一下，等对话框渲染完成
  setTimeout(async () => {
    try {
      const res = await getScores()
      const allScores = res.data || []
      
      // 统计分数分布
      const scoreRanges = {
        '0-59': 0,
        '60-69': 0,
        '70-79': 0,
        '80-89': 0,
        '90-100': 0
      }
      
      allScores.forEach(score => {
        if (score.score < 60) {
          scoreRanges['0-59']++
        } else if (score.score < 70) {
          scoreRanges['60-69']++
        } else if (score.score < 80) {
          scoreRanges['70-79']++
        } else if (score.score < 90) {
          scoreRanges['80-89']++
        } else {
          scoreRanges['90-100']++
        }
      })
      
      if (scoreDistributionDetailChart.value) {
        scoreDistributionDetailChartInstance = echarts.init(scoreDistributionDetailChart.value)
        scoreDistributionDetailChartInstance.setOption({
          tooltip: {
            trigger: 'item'
          },
          legend: {
            orient: 'vertical',
            left: 'left'
          },
          series: [{
            name: '成绩分布',
            type: 'pie',
            radius: '60%',
            data: Object.entries(scoreRanges).map(([name, value]) => ({ name, value })),
            emphasis: {
              itemStyle: {
                shadowBlur: 10,
                shadowOffsetX: 0,
                shadowColor: 'rgba(0, 0, 0, 0.5)'
              }
            },
            itemStyle: {
              color: function(params) {
                const colors = ['#ff4d4f', '#faad14', '#13c2c2', '#52c41a', '#1890ff']
                return colors[params.dataIndex]
              }
            }
          }]
        })
      }
    } catch (error) {
      console.error('初始化成绩分布详情图表失败:', error)
    }
  }, 100)
}

// 班级平均分详情
const handleClassAverageDetail = async () => {
  statsType.value = 'classAverage'
  statsDialogTitle.value = '班级平均分详情'
  statsDialogVisible.value = true
  
  // 延迟一下，等对话框渲染完成
  setTimeout(async () => {
    try {
      const res = await getClassAverageScores()
      const classAverages = res.data || []
      
      // 按班级分组
      const classGroups = {}
      classAverages.forEach(item => {
        if (!classGroups[item.class_id]) {
          classGroups[item.class_id] = []
        }
        classGroups[item.class_id].push({
          exam_sequence: item.exam_sequence,
          average_score: item.average_score
        })
      })
      
      // 准备图表数据
      const classIds = Object.keys(classGroups)
      const examSequences = [...new Set(classAverages.map(item => item.exam_sequence))].sort()
      
      // 构建系列数据
      const series = examSequences.map((examSeq, index) => {
        const colors = ['#1890ff', '#52c41a', '#faad14', '#ff4d4f', '#722ed1']
        return {
          name: `考试 ${examSeq}`,
          type: 'bar',
          data: classIds.map(classId => {
            const examData = classGroups[classId].find(item => item.exam_sequence === examSeq)
            return examData ? examData.average_score : 0
          }),
          itemStyle: {
            color: colors[index % colors.length]
          },
          label: {
            show: true,
            position: 'top',
            formatter: '{c}'
          }
        }
      })
      
      if (classAverageDetailChart.value) {
        classAverageDetailChartInstance = echarts.init(classAverageDetailChart.value)
        classAverageDetailChartInstance.setOption({
          tooltip: {
            trigger: 'axis',
            axisPointer: {
              type: 'shadow'
            }
          },
          legend: {
            data: examSequences.map(seq => `考试 ${seq}`)
          },
          grid: {
            left: '3%',
            right: '4%',
            bottom: '3%',
            containLabel: true
          },
          xAxis: {
            type: 'category',
            data: classIds,
            axisLabel: {
              interval: 0,
              rotate: 30
            }
          },
          yAxis: {
            type: 'value',
            min: 0,
            max: 100
          },
          series: series
        })
      }
    } catch (error) {
      console.error('初始化班级平均分详情图表失败:', error)
    }
  }, 100)
}

// 考试通过率详情
const handlePassRate = async () => {
  statsType.value = 'passRate'
  statsDialogTitle.value = '考试通过率详情'
  statsDialogVisible.value = true
  
  // 延迟一下，等对话框渲染完成
  setTimeout(async () => {
    try {
      const res = await getScores()
      const allScores = res.data || []
      
      // 按考试序次统计通过率
      const examPassRates = {}
      allScores.forEach(score => {
        if (!examPassRates[score.exam_sequence]) {
          examPassRates[score.exam_sequence] = { total: 0, pass: 0 }
        }
        examPassRates[score.exam_sequence].total++
        if (score.score >= 60) {
          examPassRates[score.exam_sequence].pass++
        }
      })
      
      const examSequences = Object.keys(examPassRates)
      const passRates = examSequences.map(seq => {
        const data = examPassRates[seq]
        return (data.pass / data.total) * 100
      })
      
      if (passRateDetailChart.value) {
        passRateDetailChartInstance = echarts.init(passRateDetailChart.value)
        passRateDetailChartInstance.setOption({
          tooltip: {
            trigger: 'axis',
            axisPointer: {
              type: 'shadow'
            },
            formatter: '{b}: {c}%'
          },
          grid: {
            left: '3%',
            right: '4%',
            bottom: '3%',
            containLabel: true
          },
          xAxis: {
            type: 'category',
            data: examSequences,
            axisLabel: {
              interval: 0
            }
          },
          yAxis: {
            type: 'value',
            min: 0,
            max: 100,
            axisLabel: {
              formatter: '{value}%'
            }
          },
          series: [{
            data: passRates,
            type: 'line',
            smooth: true,
            itemStyle: {
              color: '#52c41a'
            },
            areaStyle: {
              color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                { offset: 0, color: 'rgba(82, 196, 26, 0.3)' },
                { offset: 1, color: 'rgba(82, 196, 26, 0.1)' }
              ])
            },
            label: {
              show: true,
              position: 'top',
              formatter: '{c}%'
            }
          }]
        })
      }
    } catch (error) {
      console.error('初始化考试通过率详情图表失败:', error)
    }
  }, 100)
}

// 导出统计数据
const exportStatsData = () => {
  ElMessage.success('数据导出功能开发中')
}

// 窗口大小变化时调整图表
const handleResize = () => {
  scoreDistributionChartInstance?.resize()
  classAverageChartInstance?.resize()
  passRateChartInstance?.resize()
  scoreDistributionDetailChartInstance?.resize()
  classAverageDetailChartInstance?.resize()
  passRateDetailChartInstance?.resize()
}

onMounted(() => {
  getScoreList()
  // 延迟一下，等DOM渲染完成
  setTimeout(() => {
    initScoreDistributionChart()
    initClassAverageChart()
    initPassRateChart()
  }, 500)
  
  // 监听窗口大小变化
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  // 销毁图表实例
  scoreDistributionChartInstance?.dispose()
  classAverageChartInstance?.dispose()
  passRateChartInstance?.dispose()
  scoreDistributionDetailChartInstance?.dispose()
  classAverageDetailChartInstance?.dispose()
  passRateDetailChartInstance?.dispose()
  
  // 移除事件监听器
  window.removeEventListener('resize', handleResize)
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

.chart-container {
  width: 100%;
  height: 300px;
  min-width: 300px;
}

.chart-container.detail {
  width: 100%;
  height: 400px;
}
</style>
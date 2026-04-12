<template>
  <div class="course-management">
    <el-card shadow="hover" class="search-card">
      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="课程ID">
          <el-input v-model="searchForm.course_id" placeholder="请输入课程ID" />
        </el-form-item>
        <el-form-item label="课程名称">
          <el-input v-model="searchForm.course_name" placeholder="请输入课程名称" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">查询</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
      <el-button type="primary" @click="handleAdd" style="margin-top: 10px;">
        <el-icon><Plus /></el-icon> 新增课程
      </el-button>
    </el-card>

    <MyTable
      :data="courses"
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
  </div>
</template>

<script setup>
import { ref, onMounted, reactive } from 'vue'
import MyTable from '@/components/MyTable.vue'
import MyForm from '@/components/MyForm.vue'
import { getCourses, createCourse, updateCourse, deleteCourse } from '@/api/course'
import { Plus } from '@element-plus/icons-vue'

// 搜索表单
const searchForm = reactive({
  course_id: '',
  course_name: ''
})

// 表格数据
const courses = ref([])
const loading = ref(false)
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(10)

// 对话框
const dialogVisible = ref(false)
const dialogTitle = ref('新增课程')

// 表单数据
const form = reactive({
  course_id: '',
  course_name: ''
})

// 表单验证规则
const rules = {
  course_id: [
    { required: true, message: '请输入课程ID', trigger: 'blur' }
  ],
  course_name: [
    { required: true, message: '请输入课程名称', trigger: 'blur' }
  ]
}

// 表单项目
const formItems = [
  { prop: 'course_id', label: '课程ID', type: 'input', placeholder: '请输入课程ID' },
  { prop: 'course_name', label: '课程名称', type: 'input', placeholder: '请输入课程名称' }
]

// 表格列
const columns = [
  { prop: 'id', label: 'ID', width: '80' },
  { prop: 'course_id', label: '课程ID', width: '120' },
  { prop: 'course_name', label: '课程名称' },
  { prop: 'create_time', label: '创建时间', width: '180' },
  { prop: 'update_time', label: '更新时间', width: '180' }
]

// 获取课程列表
const getCourseList = async () => {
  loading.value = true
  try {
    const res = await getCourses({ skip: (currentPage.value - 1) * pageSize.value, limit: pageSize.value })
    courses.value = res.data || []
    total.value = res.data?.length || 0
  } catch (error) {
    console.error('获取课程列表失败:', error)
  } finally {
    loading.value = false
  }
}

// 搜索课程
const handleSearch = async () => {
  loading.value = true
  try {
    // 过滤掉空值
    const filters = Object.fromEntries(
      Object.entries(searchForm).filter(([_, value]) => value !== '')
    )
    if (Object.keys(filters).length > 0) {
      // 这里简化处理，实际应该调用后端的搜索接口
      const res = await getCourses()
      courses.value = res.data?.filter(item => {
        return Object.entries(filters).every(([key, value]) => {
          return item[key]?.includes(value)
        })
      }) || []
      total.value = courses.value.length
    } else {
      await getCourseList()
    }
  } catch (error) {
    console.error('搜索课程失败:', error)
  } finally {
    loading.value = false
  }
}

// 重置搜索
const handleReset = () => {
  Object.keys(searchForm).forEach(key => {
    searchForm[key] = ''
  })
  getCourseList()
}

// 分页处理
const handleSizeChange = (size) => {
  pageSize.value = size
  getCourseList()
}

const handleCurrentChange = (current) => {
  currentPage.value = current
  getCourseList()
}

// 新增课程
const handleAdd = () => {
  dialogTitle.value = '新增课程'
  // 重置表单
  Object.keys(form).forEach(key => {
    form[key] = ''
  })
  dialogVisible.value = true
}

// 编辑课程
const handleEdit = (row) => {
  dialogTitle.value = '编辑课程'
  // 填充表单
  Object.keys(form).forEach(key => {
    form[key] = row[key] || ''
  })
  dialogVisible.value = true
}

// 删除课程
const handleDelete = (row) => {
  ElMessageBox.confirm('确定要删除该课程吗？', '警告', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await deleteCourse(row.id)
      ElMessage.success('删除成功')
      getCourseList()
    } catch (error) {
      console.error('删除课程失败:', error)
      ElMessage.error('删除失败')
    }
  }).catch(() => {
    // 取消删除
  })
}

// 提交表单
const handleFormSubmit = async () => {
  try {
    if (dialogTitle.value === '新增课程') {
      await createCourse(form)
      ElMessage.success('新增成功')
    } else {
      // 查找当前编辑的课程ID
      const currentCourse = courses.value.find(item => 
        item.course_id === form.course_id
      )
      if (currentCourse) {
        await updateCourse(currentCourse.id, form)
        ElMessage.success('更新成功')
      }
    }
    dialogVisible.value = false
    getCourseList()
  } catch (error) {
    console.error('提交表单失败:', error)
    ElMessage.error('操作失败')
  }
}

// 导入Element Plus组件
import { ElMessageBox, ElMessage } from 'element-plus'

onMounted(() => {
  getCourseList()
})
</script>

<style scoped>
.course-management {
  width: 100%;
}

.search-card {
  margin-bottom: 20px;
}

.search-form {
  margin-bottom: 10px;
}
</style>
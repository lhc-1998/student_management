<template>
  <div class="student-detail">
    <el-card shadow="hover">
      <template #header>
        <div class="card-header">
          <span>学生详情</span>
          <el-button type="primary" @click="goBack">返回</el-button>
        </div>
      </template>
      <el-form :model="student" label-width="120px">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="学号">
              <el-input v-model="student.student_id" disabled />
            </el-form-item>
            <el-form-item label="姓名">
              <el-input v-model="student.name" disabled />
            </el-form-item>
            <el-form-item label="班级">
              <el-input :value="student.class_name || student.class_id" disabled />
            </el-form-item>
            <el-form-item label="顾问教师">
              <el-input :value="student.advisor_name || student.advisor_id" disabled />
            </el-form-item>
            <el-form-item label="年龄">
              <el-input v-model="student.age" disabled />
            </el-form-item>
            <el-form-item label="性别">
              <el-input v-model="student.gender" disabled />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="籍贯">
              <el-input v-model="student.hometown" disabled />
            </el-form-item>
            <el-form-item label="毕业院校">
              <el-input v-model="student.school" disabled />
            </el-form-item>
            <el-form-item label="专业">
              <el-input v-model="student.major" disabled />
            </el-form-item>
            <el-form-item label="入学日期">
              <el-input v-model="student.enrollment_date" disabled />
            </el-form-item>
            <el-form-item label="毕业日期">
              <el-input v-model="student.graduation_date" disabled />
            </el-form-item>
            <el-form-item label="学历">
              <el-input v-model="student.education" disabled />
            </el-form-item>
          </el-col>
        </el-row>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { getStudentById } from '@/api/student'

const router = useRouter()
const route = useRoute()

const student = ref({})
const loading = ref(false)

// 获取学生详情
const getStudentDetail = async () => {
  loading.value = true
  try {
    const studentId = route.params.id
    const res = await getStudentById(studentId)
    student.value = res.data || {}
  } catch (error) {
    console.error('获取学生详情失败:', error)
  } finally {
    loading.value = false
  }
}

// 返回列表页
const goBack = () => {
  router.push('/students')
}

onMounted(() => {
  getStudentDetail()
})
</script>

<style scoped>
.student-detail {
  width: 100%;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
<template>
  <div class="my-form">
    <el-form
      :model="form"
      :rules="rules"
      ref="formRef"
      label-width="100px"
    >
      <el-form-item
        v-for="item in formItems"
        :key="item.prop"
        :label="item.label"
        :prop="item.prop"
      >
        <el-input
          v-if="item.type === 'input'"
          v-model="form[item.prop]"
          :placeholder="item.placeholder"
          :disabled="item.disabled"
        />
        <el-select
          v-else-if="item.type === 'select'"
          v-model="form[item.prop]"
          :placeholder="item.placeholder"
          :disabled="item.disabled"
        >
          <el-option
            v-for="option in (item.options && item.options.value ? item.options.value : item.options)"
            :key="option.value"
            :label="option.label"
            :value="option.value"
          />
        </el-select>
        <el-date-picker
          v-else-if="item.type === 'date'"
          v-model="form[item.prop]"
          type="date"
          :placeholder="item.placeholder"
          :disabled="item.disabled"
          value-format="YYYY-MM-DD"
        />
        <el-date-picker
          v-else-if="item.type === 'datetime'"
          v-model="form[item.prop]"
          type="datetime"
          :placeholder="item.placeholder"
          :disabled="item.disabled"
          value-format="YYYY-MM-DD HH:mm:ss"
        />
        <el-input-number
          v-else-if="item.type === 'number'"
          v-model="form[item.prop]"
          :min="item.min"
          :max="item.max"
          :step="item.step"
          :disabled="item.disabled"
        />
        <el-checkbox
          v-else-if="item.type === 'checkbox'"
          v-model="form[item.prop]"
          :disabled="item.disabled"
        >{{ item.label }}</el-checkbox>
        <el-radio-group
          v-else-if="item.type === 'radio'"
          v-model="form[item.prop]"
          :disabled="item.disabled"
        >
          <el-radio
            v-for="option in (item.options && item.options.value ? item.options.value : item.options)"
            :key="option.value"
            :label="option.value"
          >{{ option.label }}</el-radio>
        </el-radio-group>
      </el-form-item>
      <el-form-item>
        <el-button type="primary" @click="handleSubmit">提交</el-button>
        <el-button @click="handleReset">重置</el-button>
        <el-button @click="handleCancel" v-if="showCancel">取消</el-button>
      </el-form-item>
    </el-form>
  </div>
</template>

<script setup>
import { defineProps, defineEmits, ref } from 'vue'

const props = defineProps({
  form: {
    type: Object,
    default: () => ({})
  },
  formItems: {
    type: Array,
    default: () => []
  },
  rules: {
    type: Object,
    default: () => ({})
  },
  showCancel: {
    type: Boolean,
    default: true
  }
})

const emit = defineEmits(['submit', 'reset', 'cancel'])

const formRef = ref(null)

const handleSubmit = async () => {
  if (!formRef.value) return
  try {
    await formRef.value.validate()
    emit('submit', props.form)
  } catch (error) {
    console.error('表单验证失败:', error)
  }
}

const handleReset = () => {
  if (formRef.value) {
    formRef.value.resetFields()
    emit('reset')
  }
}

const handleCancel = () => {
  emit('cancel')
}
</script>

<style scoped>
.my-form {
  width: 100%;
  background-color: #fff;
  border-radius: 4px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
  padding: 20px;
  margin-bottom: 20px;
}
</style>
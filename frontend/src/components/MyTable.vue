<template>
  <div class="my-table">
    <el-table
      :data="data"
      style="width: 100%"
      border
      v-loading="loading"
    >
      <el-table-column
        v-for="column in columns"
        :key="column.prop"
        :prop="column.prop"
        :label="column.label"
        :width="column.width"
        :sortable="column.sortable"
      >
        <template v-if="column.template" #default="scope">
          <slot :name="column.template" :row="scope.row" />
        </template>
        <template v-else-if="column.formatter" #default="scope">
          {{ column.formatter(scope.row) }}
        </template>
      </el-table-column>
      <el-table-column
        v-if="showAction"
        label="操作"
        width="150"
        fixed="right"
      >
        <template #default="scope">
          <slot name="action" :row="scope.row" />
        </template>
      </el-table-column>
    </el-table>
    <div class="pagination" v-if="showPagination">
      <el-pagination
        background
        layout="prev, pager, next, jumper, ->, total"
        :total="total"
        :page-size="pageSize"
        :current-page="currentPage"
        @size-change="handleSizeChange"
        @current-change="handleCurrentChange"
      />
    </div>
  </div>
</template>

<script setup>
import { defineProps, defineEmits } from 'vue'

const props = defineProps({
  data: {
    type: Array,
    default: () => []
  },
  columns: {
    type: Array,
    default: () => []
  },
  loading: {
    type: Boolean,
    default: false
  },
  showAction: {
    type: Boolean,
    default: true
  },
  showPagination: {
    type: Boolean,
    default: true
  },
  total: {
    type: Number,
    default: 0
  },
  pageSize: {
    type: Number,
    default: 10
  },
  currentPage: {
    type: Number,
    default: 1
  }
})

const emit = defineEmits(['sizeChange', 'currentChange'])

const handleSizeChange = (size) => {
  emit('sizeChange', size)
}

const handleCurrentChange = (current) => {
  emit('currentChange', current)
}
</script>

<style scoped>
.my-table {
  width: 100%;
  background-color: #fff;
  border-radius: 4px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
  padding: 20px;
  margin-bottom: 20px;
}

.pagination {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}
</style>
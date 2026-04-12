<template>
  <div class="my-chart">
    <div ref="chartRef" style="width: 100%; height: 400px;" />
  </div>
</template>

<script setup>
import { ref, onMounted, watch, onUnmounted, nextTick } from 'vue'
import * as echarts from 'echarts'

const props = defineProps({
  chartType: {
    type: String,
    default: 'bar'
  },
  data: {
    type: [Array, Object],
    default: () => ({})
  },
  options: {
    type: Object,
    default: () => ({})
  }
})

const chartRef = ref(null)
let chartInstance = null

const initChart = async () => {
  await nextTick()
  console.log('初始化图表:', chartRef.value)
  if (!chartRef.value) return
  // 检查是否已经有图表实例，如果有则销毁
  if (chartInstance) {
    chartInstance.dispose()
  }
  chartInstance = echarts.init(chartRef.value)
  console.log('图表实例创建成功:', chartInstance)
  updateChart()
}

const updateChart = () => {
  console.log('更新图表:', chartInstance, props.data)
  if (!chartInstance) {
    console.log('图表实例不存在，重新初始化')
    initChart()
    return
  }
  
  let seriesData = props.data
  let legendData = []
  
  // 处理直接传递的数据数组（如饼图数据）
  if (Array.isArray(props.data)) {
    seriesData = props.data
    legendData = props.data.map(item => item.name)
  } else {
    // 处理对象格式的数据
    seriesData = props.data.seriesData || []
    legendData = props.data.seriesData?.map(item => item.name) || []
  }
  
  const options = {
    title: props.options.title || {
      text: props.options.titleText || '',
      left: 'center'
    },
    tooltip: props.options.tooltip || {
      trigger: props.chartType === 'pie' ? 'item' : 'axis'
    },
    legend: props.chartType === 'pie' ? {
      data: legendData,
      bottom: 0
    } : {
      show: false
    },
    xAxis: props.chartType !== 'pie' ? {
      type: 'category',
      data: props.data.xAxis || []
    } : undefined,
    yAxis: props.chartType !== 'pie' ? {
      type: 'value'
    } : undefined,
    series: [
      {
        name: props.data.seriesName || '',
        type: props.chartType,
        data: seriesData,
        itemStyle: props.options.itemStyle || {}
      }
    ]
  }
  
  console.log('图表选项:', options)
  chartInstance.setOption(options, true)
  console.log('图表更新成功')
}

const handleResize = () => {
  chartInstance?.resize()
}

onMounted(() => {
  initChart()
  window.addEventListener('resize', handleResize)
})

watch(
  () => props.data,
  () => {
    updateChart()
  },
  { deep: true }
)

watch(
  () => props.options,
  () => {
    updateChart()
  },
  { deep: true }
)

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  chartInstance?.dispose()
})
</script>

<style scoped>
.my-chart {
  background-color: #fff;
  border-radius: 4px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
  padding: 20px;
  margin-bottom: 20px;
  height: 400px;
}
</style>
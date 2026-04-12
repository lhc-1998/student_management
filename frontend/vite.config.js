import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { resolve } from 'path'

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: {
      '@': resolve(__dirname, 'src')
    },
    // 确保优先使用前端目录的node_modules
    modules: [
      resolve(__dirname, 'node_modules'),
      'node_modules'
    ]
  }
})
import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 60000,
  headers: {
    'Content-Type': 'multipart/form-data'
  }
})

// 上传文件进行检测
export const detectDocument = (file, targetAigcRate = null, watermarkName = '智心') => {
  const formData = new FormData()
  formData.append('file', file)
  
  // 如果设置了目标AIGC率，添加到请求中
  if (targetAigcRate !== null) {
    formData.append('target_aigc_rate', targetAigcRate)
  }
  
  // 添加水印名称
  formData.append('watermark_name', watermarkName)
  
  return api.post('/detect', formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}

// 获取检测结果
export const getResult = (detectionId) => {
  return api.get(`/result/${detectionId}`)
}

// 获取PDF报告
export const getReportUrl = (detectionId) => {
  return `/api/report/${detectionId}`
}

export default api

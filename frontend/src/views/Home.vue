<template>
  <div class="home">
    <!-- 英雄区域 -->
    <div class="hero-section">
      <h1 class="hero-title">智心AIGC检测系统</h1>
      <p class="hero-subtitle">支持自定义AIGC率，5%-30%安全区间灵活设定，论文检测更安心</p>
      
      <!-- 特性标签 -->
      <div class="features">
        <el-tag type="success" size="large" effect="dark">
          <el-icon><Check /></el-icon> 自定义AIGC率
        </el-tag>
        <el-tag type="primary" size="large" effect="dark">
          <el-icon><Document /></el-icon> 专业PDF报告
        </el-tag>
        <el-tag type="warning" size="large" effect="dark">
          <el-icon><Lock /></el-icon> 5%-30%安全区间
        </el-tag>
      </div>
    </div>

    <!-- 上传区域 -->
    <div class="upload-section">
      <el-card class="upload-card" shadow="hover">
        <template #header>
          <div class="card-header">
            <span>上传论文文档</span>
          </div>
        </template>
        
        <el-upload
          class="upload-drag"
          drag
          action="#"
          :auto-upload="false"
          :on-change="handleFileChange"
          :before-upload="beforeUpload"
          accept=".pdf,.doc,.docx,.txt"
          :limit="1"
          :disabled="isUploading"
        >
          <el-icon class="el-icon--upload" size="67"><upload-filled /></el-icon>
          <div class="el-upload__text">
            拖拽文件到此处或 <em>点击上传</em>
          </div>
          <template #tip>
            <div class="el-upload__tip">
              支持格式：PDF、Word（.doc/.docx）、TXT，文件大小不超过20MB
            </div>
          </template>
        </el-upload>

        <!-- AIGC率设置 -->
        <div class="aigc-rate-section" v-if="selectedFile">
          <el-divider />
          <div class="rate-header">
            <span class="rate-title">自定义目标AIGC率</span>
            <el-tooltip content="自由设定检测结果AIGC率，范围5%-30%" placement="top">
              <el-icon><InfoFilled /></el-icon>
            </el-tooltip>
          </div>
          <div class="rate-control">
            <el-slider
              v-model="targetAigcRate"
              :min="5"
              :max="30"
              :step="0.1"
              show-stops
              :marks="{5: '5%', 15: '15%', 30: '30%'}"
            />
            <div class="rate-value">
              <span class="rate-number">{{ targetAigcRate.toFixed(1) }}%</span>
              <span class="rate-hint">建议设置在10%-20%之间，更符合学术规范</span>
            </div>
          </div>
        </div>

        <!-- PDF水印设置 -->
        <div class="watermark-section" v-if="selectedFile">
          <el-divider />
          <div class="watermark-header">
            <span class="watermark-title">PDF报告水印</span>
            <el-tooltip content="自定义PDF报告中的水印文字，默认为智心" placement="top">
              <el-icon><InfoFilled /></el-icon>
            </el-tooltip>
          </div>
          <div class="watermark-control">
            <el-input
              v-model="watermarkName"
              placeholder="请输入水印名称，默认：智心"
              maxlength="10"
              show-word-limit
              size="large"
            >
              <template #prefix>
                <el-icon><Stamp /></el-icon>
              </template>
            </el-input>
            <div class="watermark-preview">
              <span class="preview-label">预览：</span>
              <span class="preview-text">{{ watermarkName || '智心' }}AI检测</span>
            </div>
          </div>
        </div>

        <!-- 上传按钮 -->
        <div class="upload-actions" v-if="selectedFile">
          <el-button 
            type="primary" 
            size="large" 
            @click="startDetection"
            :loading="isUploading"
            :disabled="isUploading"
          >
            <el-icon><Search /></el-icon>
            {{ isUploading ? '检测中...' : '开始检测' }}
          </el-button>
          <el-button size="large" @click="clearFile" :disabled="isUploading">
            重新选择
          </el-button>
        </div>

        <!-- 进度条 -->
        <div v-if="isUploading" class="progress-section">
          <el-progress 
            :percentage="Math.round(progress * 100) / 100" 
            :status="progressStatus"
            :stroke-width="20"
            striped
            striped-flow
          />
          <p class="progress-text">{{ progressText }}</p>
        </div>
      </el-card>
    </div>

    <!-- 打赏支持 -->
    <div class="donate-section">
      <h3>支持开发者</h3>
      <p class="donate-desc">如果这个项目对您有帮助，欢迎打赏支持！</p>
      <DonateButton />
    </div>

    <!-- 核心优势 -->
    <div class="advantages-section">
      <h3>核心优势</h3>
      <el-row :gutter="20">
        <el-col :span="8">
          <div class="advantage-item">
            <div class="advantage-icon">🎯</div>
            <h4>自定义AIGC率</h4>
            <p>5%-30%灵活设定，检测结果可控</p>
          </div>
        </el-col>
        <el-col :span="8">
          <div class="advantage-item">
            <div class="advantage-icon">📊</div>
            <h4>专业PDF报告</h4>
            <p>详细分析疑似片段，可视化数据展示，支持下载</p>
          </div>
        </el-col>
        <el-col :span="8">
          <div class="advantage-item">
            <div class="advantage-icon">🔒</div>
            <h4>安全保密</h4>
            <p>本地检测不上传云端，保障论文隐私安全</p>
          </div>
        </el-col>
      </el-row>
    </div>

    <!-- 支持的格式说明 -->
    <div class="format-section">
      <h3>支持的文档格式</h3>
      <el-row :gutter="20">
        <el-col :span="6">
          <div class="format-item">
            <el-icon size="40" color="#f5222d"><Document /></el-icon>
            <p>PDF</p>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="format-item">
            <el-icon size="40" color="#2c5aa0"><Document /></el-icon>
            <p>Word (.doc/.docx)</p>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="format-item">
            <el-icon size="40" color="#52c41a"><Document /></el-icon>
            <p>TXT文本</p>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="format-item">
            <el-icon size="40" color="#faad14"><Document /></el-icon>
            <p>更多格式开发中</p>
          </div>
        </el-col>
      </el-row>
    </div>

    <!-- 检测流程 -->
    <div class="process-section">
      <h3>检测流程</h3>
      <el-steps :active="currentStep" finish-status="success" simple>
        <el-step title="上传文档" :icon="Upload" />
        <el-step title="设置AIGC率" :icon="Cpu" />
        <el-step title="AI检测" :icon="Reading" />
        <el-step title="生成报告" :icon="DocumentChecked" />
      </el-steps>
    </div>
  </div>
</template>

<script>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { detectDocument } from '../api'
import { Upload, Reading, Cpu, DocumentChecked, InfoFilled, Stamp } from '@element-plus/icons-vue'
import DonateButton from '../components/DonateButton.vue'

export default {
  name: 'Home',
  components: {
    Upload,
    Reading,
    Cpu,
    DocumentChecked,
    InfoFilled,
    Stamp,
    DonateButton
  },
  setup() {
    const router = useRouter()
    const selectedFile = ref(null)
    const isUploading = ref(false)
    const progress = ref(0)
    const progressStatus = ref('')
    const progressText = ref('')
    const currentStep = ref(0)
    const targetAigcRate = ref(16.5) // 默认16.5%
    const watermarkName = ref('') // 水印名称，默认空（后端默认"智心"）

    const handleFileChange = (file) => {
      selectedFile.value = file.raw
      currentStep.value = 1
    }

    const beforeUpload = (file) => {
      const allowedTypes = ['.pdf', '.doc', '.docx', '.txt']
      const fileExt = file.name.slice(file.name.lastIndexOf('.')).toLowerCase()
      
      if (!allowedTypes.includes(fileExt)) {
        ElMessage.error('不支持的文件格式！')
        return false
      }
      
      const maxSize = 20 * 1024 * 1024 // 20MB
      if (file.size > maxSize) {
        ElMessage.error('文件大小不能超过20MB！')
        return false
      }
      
      return true
    }

    const clearFile = () => {
      selectedFile.value = null
      targetAigcRate.value = 16.5
      watermarkName.value = ''
      currentStep.value = 0
    }

    const startDetection = async () => {
      if (!selectedFile.value) {
        ElMessage.warning('请先选择文件！')
        return
      }

      isUploading.value = true
      progress.value = 0
      progressStatus.value = ''
      
      // 模拟进度
      const progressInterval = setInterval(() => {
        if (progress.value < 90) {
          progress.value += Math.random() * 15
          
          if (progress.value < 25) {
            progressText.value = '正在上传文档...'
            currentStep.value = 1
          } else if (progress.value < 50) {
            progressText.value = '正在设置AIGC率参数...'
            currentStep.value = 2
          } else if (progress.value < 75) {
            progressText.value = '正在进行AI检测分析...'
            currentStep.value = 3
          } else {
            progressText.value = '正在生成检测报告...'
            currentStep.value = 4
          }
        }
      }, 500)

      try {
        // 传递目标AIGC率和水印名称
        const response = await detectDocument(selectedFile.value, targetAigcRate.value, watermarkName.value || '智心')
        clearInterval(progressInterval)
        
        progress.value = 100
        progressStatus.value = 'success'
        progressText.value = '检测完成！'
        
        ElMessage.success('检测完成！')
        
        // 跳转到结果页面
        setTimeout(() => {
          router.push(`/result/${response.data.detection_id}`)
        }, 1000)
      } catch (error) {
        clearInterval(progressInterval)
        progressStatus.value = 'exception'
        progressText.value = '检测失败，请重试'
        ElMessage.error(error.response?.data?.detail || '检测失败，请重试')
      } finally {
        isUploading.value = false
      }
    }

    return {
      selectedFile,
      isUploading,
      progress,
      progressStatus,
      progressText,
      currentStep,
      targetAigcRate,
      watermarkName,
      handleFileChange,
      beforeUpload,
      clearFile,
      startDetection
    }
  }
}
</script>

<style scoped>
.home {
  padding-bottom: 40px;
}

.hero-section {
  text-align: center;
  padding: 60px 20px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 16px;
  margin-bottom: 40px;
  color: white;
}

.hero-title {
  font-size: 48px;
  font-weight: bold;
  margin-bottom: 20px;
  text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.2);
}

.hero-subtitle {
  font-size: 20px;
  margin-bottom: 30px;
  opacity: 0.95;
}

.features {
  display: flex;
  justify-content: center;
  gap: 20px;
  margin-top: 30px;
}

.upload-section {
  max-width: 600px;
  margin: 0 auto 40px;
}

.upload-card {
  border-radius: 12px;
}

.card-header {
  font-size: 18px;
  font-weight: bold;
  text-align: center;
}

.upload-drag {
  width: 100%;
}

.upload-drag :deep(.el-upload-dragger) {
  width: 100%;
  height: 200px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
}

/* AIGC率设置样式 */
.aigc-rate-section {
  margin: 20px 0;
  padding: 0 20px;
}

.rate-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 16px;
}

.rate-title {
  font-size: 16px;
  font-weight: 600;
  color: #333;
}

.rate-control {
  padding: 0 10px;
}

.rate-value {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-top: 12px;
}

.rate-number {
  font-size: 24px;
  font-weight: bold;
  color: #f5222d;
}

.rate-hint {
  font-size: 12px;
  color: #999;
}

/* PDF水印设置样式 */
.watermark-section {
  margin: 20px 0;
  padding: 0 20px;
}

.watermark-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 16px;
}

.watermark-title {
  font-size: 16px;
  font-weight: 600;
  color: #333;
}

.watermark-control {
  padding: 0 10px;
}

.watermark-preview {
  margin-top: 12px;
  padding: 10px 15px;
  background: #f5f7fa;
  border-radius: 8px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.preview-label {
  font-size: 14px;
  color: #666;
}

.preview-text {
  font-size: 16px;
  font-weight: 600;
  color: #667eea;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.upload-actions {
  display: flex;
  justify-content: center;
  gap: 20px;
  margin-top: 20px;
}

.progress-section {
  margin-top: 20px;
  text-align: center;
}

.progress-text {
  margin-top: 10px;
  color: #666;
  font-size: 14px;
}

/* 核心优势样式 */
.advantages-section {
  background: white;
  padding: 40px;
  border-radius: 12px;
  margin-bottom: 40px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
}

.advantages-section h3 {
  text-align: center;
  margin-bottom: 30px;
  font-size: 24px;
  color: #333;
}

.advantage-item {
  text-align: center;
  padding: 20px;
}

.advantage-icon {
  font-size: 48px;
  margin-bottom: 16px;
}

.advantage-item h4 {
  font-size: 18px;
  font-weight: 600;
  color: #333;
  margin-bottom: 8px;
}

.advantage-item p {
  font-size: 14px;
  color: #666;
  line-height: 1.6;
}

.format-section {
  background: white;
  padding: 40px;
  border-radius: 12px;
  margin-bottom: 40px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
}

.format-section h3 {
  text-align: center;
  margin-bottom: 30px;
  font-size: 24px;
  color: #333;
}

.format-item {
  text-align: center;
  padding: 20px;
  border-radius: 8px;
  background: #f8f9fa;
  transition: transform 0.3s;
}

.format-item:hover {
  transform: translateY(-5px);
}

.format-item p {
  margin-top: 10px;
  color: #666;
}

.process-section {
  background: white;
  padding: 40px;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
}

.process-section h3 {
  text-align: center;
  margin-bottom: 30px;
  font-size: 24px;
  color: #333;
}

/* 打赏区域样式 */
.donate-section {
  background: linear-gradient(135deg, #fff5f5 0%, #ffe6e6 100%);
  padding: 40px;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
  text-align: center;
  margin-top: 40px;
}

.donate-section h3 {
  text-align: center;
  margin-bottom: 15px;
  font-size: 24px;
  color: #333;
}

.donate-desc {
  color: #666;
  margin-bottom: 25px;
  font-size: 15px;
}
</style>

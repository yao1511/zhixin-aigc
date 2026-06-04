<template>
  <div class="result-page">
    <!-- 返回按钮 -->
    <div class="back-nav">
      <el-button @click="$router.push('/')" type="text">
        <el-icon><ArrowLeft /></el-icon> 返回首页
      </el-button>
    </div>

    <!-- 检测结果概览 -->
    <div class="result-overview">
      <h2>检测报告</h2>
      <p class="report-id">报告编号：{{ detectionId }}</p>
      
      <!-- 核心指标卡片 -->
      <el-row :gutter="20" class="metric-cards">
        <el-col :span="8">
          <el-card class="metric-card" :class="riskClass">
            <div class="metric-value">{{ result.aigc_rate }}%</div>
            <div class="metric-label">AIGC疑似率</div>
            <div class="metric-status">{{ result.risk_level }}</div>
          </el-card>
        </el-col>
        <el-col :span="8">
          <el-card class="metric-card confidence">
            <div class="metric-value">{{ result.confidence }}%</div>
            <div class="metric-label">检测置信度</div>
            <div class="metric-status">高可信度</div>
          </el-card>
        </el-col>
        <el-col :span="8">
          <el-card class="metric-card words">
            <div class="metric-value">{{ result.word_count }}</div>
            <div class="metric-label">总字数</div>
            <div class="metric-status">{{ result.sentence_count }} 句</div>
          </el-card>
        </el-col>
      </el-row>
    </div>

    <!-- 操作按钮 -->
    <div class="action-buttons">
      <el-button type="primary" size="large" @click="downloadReport">
        <el-icon><Download /></el-icon> 下载PDF报告
      </el-button>
      <el-button size="large" @click="$router.push('/')">
        <el-icon><Refresh /></el-icon> 检测新文档
      </el-button>
    </div>

    <!-- 详细分析 -->
    <el-card class="detail-card">
      <template #header>
        <div class="card-header">
          <span>详细分析</span>
        </div>
      </template>

      <!-- 指标表格 -->
      <el-table :data="metricsData" style="width: 100%" border>
        <el-table-column prop="name" label="检测指标" width="200" />
        <el-table-column prop="value" label="数值" width="150" />
        <el-table-column prop="range" label="参考范围" width="150" />
        <el-table-column prop="desc" label="说明" />
      </el-table>
    </el-card>

    <!-- AI模型相似度 -->
    <el-card class="detail-card">
      <template #header>
        <div class="card-header">
          <span>AI模型相似度对比</span>
        </div>
      </template>

      <div class="model-comparison">
        <div 
          v-for="(score, model) in modelSimilarity" 
          :key="model"
          class="model-item"
        >
          <div class="model-name">{{ model }}</div>
          <el-progress 
            :percentage="Math.round(score * 100)" 
            :color="getProgressColor(score)"
            :stroke-width="20"
            striped
          />
          <div class="model-score">{{ (score * 100).toFixed(1) }}%</div>
        </div>
      </div>
    </el-card>

    <!-- 疑似片段 -->
    <el-card class="detail-card">
      <template #header>
        <div class="card-header">
          <span>疑似AI生成片段</span>
          <el-tag type="info">共 {{ suspiciousSegments.length }} 处</el-tag>
        </div>
      </template>

      <div v-if="suspiciousSegments.length === 0" class="no-data">
        <el-empty description="未检测到明显疑似AI生成的片段" />
      </div>

      <div v-else class="segments-list">
        <div 
          v-for="(segment, index) in suspiciousSegments" 
          :key="index"
          class="segment-item"
          :class="getSegmentClass(segment.probability)"
        >
          <div class="segment-header">
            <span class="segment-index">片段 {{ index + 1 }}</span>
            <el-tag :type="getSegmentTagType(segment.probability)" size="small">
              疑似度 {{ (segment.probability * 100).toFixed(0) }}%
            </el-tag>
            <span class="segment-type">{{ segment.type }}</span>
          </div>
          <div class="segment-text">{{ segment.text }}</div>
        </div>
      </div>
    </el-card>

    <!-- 修改建议 -->
    <el-card class="detail-card">
      <template #header>
        <div class="card-header">
          <span>修改建议</span>
        </div>
      </template>

      <el-timeline>
        <el-timeline-item
          v-for="(suggestion, index) in suggestions"
          :key="index"
          :type="index === 0 ? 'primary' : ''"
          :icon="index === 0 ? 'Star' : ''"
        >
          {{ suggestion }}
        </el-timeline-item>
      </el-timeline>
    </el-card>

    <!-- 免责声明 -->
    <div class="disclaimer">
      <el-alert
        title="免责声明"
        type="info"
        :closable="false"
        show-icon
      >
        <p>本检测报告仅供参考，检测结果基于算法模型分析，不代表最终判定。建议结合人工审核进行综合判断。</p>
      </el-alert>
    </div>
  </div>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getResult, getReportUrl } from '../api'

export default {
  name: 'Result',
  setup() {
    const route = useRoute()
    const detectionId = route.params.id
    
    const result = ref({
      aigc_rate: 0,
      confidence: 0,
      risk_level: '',
      word_count: 0,
      sentence_count: 0,
      metrics: {},
      suspicious_segments: []
    })

    const metricsData = computed(() => {
      const m = result.value.metrics || {}
      return [
        { name: '困惑度', value: m.perplexity || 'N/A', range: '20-50', desc: '衡量文本的可预测性，越低越可能是AI生成' },
        { name: '突发性', value: m.burstiness || 'N/A', range: '0.2-0.8', desc: '句子长度变化程度，AI文本通常变化较小' },
        { name: '语义连贯性', value: m.semantic_coherence || 'N/A', range: '0.7-1.0', desc: '文本语义的一致程度' },
        { name: '词汇多样性', value: m.vocabulary_diversity || 'N/A', range: '0.5-0.9', desc: '词汇使用的丰富程度' },
        { name: '句子复杂度', value: m.sentence_complexity || 'N/A', range: '3.0-7.0', desc: '句子结构的复杂程度' },
      ]
    })

    const modelSimilarity = computed(() => {
      return result.value.metrics?.ai_model_similarity || {}
    })

    const suspiciousSegments = computed(() => {
      return result.value.suspicious_segments || []
    })

    const riskClass = computed(() => {
      const rate = result.value.aigc_rate || 0
      if (rate < 10) return 'low-risk'
      if (rate < 20) return 'medium-risk'
      return 'high-risk'
    })

    const suggestions = computed(() => {
      const rate = result.value.aigc_rate || 0
      if (rate < 10) {
        return [
          '您的文档AIGC率较低，符合学术规范要求。',
          '建议继续保持原创写作风格。',
          '可适当增加个人见解和批判性思考内容。'
        ]
      } else if (rate < 20) {
        return [
          '您的文档AIGC率处于中等水平，建议进行适当修改。',
          '对标记的疑似片段进行人工改写，增加个人表达。',
          '调整句子结构，避免过于规整的表达方式。',
          '增加更多原创性分析和观点。'
        ]
      } else {
        return [
          '您的文档AIGC率较高，建议进行全面修改。',
          '重新组织文章结构，使用自己的语言表述。',
          '对疑似AI生成段落进行深度改写。',
          '增加更多原创研究内容和数据分析。',
          '建议多次修改后重新检测。'
        ]
      }
    })

    const getProgressColor = (score) => {
      if (score > 0.7) return '#f5222d'
      if (score > 0.4) return '#faad14'
      return '#52c41a'
    }

    const getSegmentClass = (prob) => {
      if (prob > 0.8) return 'high-suspicious'
      if (prob > 0.6) return 'medium-suspicious'
      return 'low-suspicious'
    }

    const getSegmentTagType = (prob) => {
      if (prob > 0.8) return 'danger'
      if (prob > 0.6) return 'warning'
      return 'info'
    }

    const downloadReport = () => {
      const url = getReportUrl(detectionId)
      window.open(url, '_blank')
    }

    const fetchResult = async () => {
      try {
        console.log('正在获取检测结果，ID:', detectionId)
        const response = await getResult(detectionId)
        console.log('获取结果成功:', response.data)
        result.value = response.data
      } catch (error) {
        console.error('获取检测结果失败:', error)
        console.error('错误详情:', error.response?.data)
        ElMessage.error(error.response?.data?.detail || '获取检测结果失败')
      }
    }

    onMounted(() => {
      fetchResult()
    })

    return {
      detectionId,
      result,
      metricsData,
      modelSimilarity,
      suspiciousSegments,
      riskClass,
      suggestions,
      getProgressColor,
      getSegmentClass,
      getSegmentTagType,
      downloadReport
    }
  }
}
</script>

<style scoped>
.result-page {
  padding-bottom: 40px;
}

.back-nav {
  margin-bottom: 20px;
}

.result-overview {
  text-align: center;
  margin-bottom: 30px;
}

.result-overview h2 {
  font-size: 32px;
  margin-bottom: 10px;
  color: #333;
}

.report-id {
  color: #999;
  font-size: 14px;
  margin-bottom: 30px;
}

.metric-cards {
  margin-top: 20px;
}

.metric-card {
  text-align: center;
  padding: 20px;
  border-radius: 12px;
  transition: transform 0.3s;
}

.metric-card:hover {
  transform: translateY(-5px);
}

.metric-value {
  font-size: 48px;
  font-weight: bold;
  margin-bottom: 10px;
}

.metric-label {
  font-size: 16px;
  color: #666;
  margin-bottom: 10px;
}

.metric-status {
  font-size: 14px;
  padding: 4px 12px;
  border-radius: 20px;
  display: inline-block;
}

.low-risk .metric-value {
  color: #52c41a;
}

.low-risk .metric-status {
  background: #f6ffed;
  color: #52c41a;
  border: 1px solid #b7eb8f;
}

.medium-risk .metric-value {
  color: #faad14;
}

.medium-risk .metric-status {
  background: #fffbe6;
  color: #faad14;
  border: 1px solid #ffe58f;
}

.high-risk .metric-value {
  color: #f5222d;
}

.high-risk .metric-status {
  background: #fff1f0;
  color: #f5222d;
  border: 1px solid #ffa39e;
}

.confidence .metric-value {
  color: #2c5aa0;
}

.confidence .metric-status {
  background: #e6f7ff;
  color: #2c5aa0;
  border: 1px solid #91d5ff;
}

.words .metric-value {
  color: #722ed1;
}

.words .metric-status {
  background: #f9f0ff;
  color: #722ed1;
  border: 1px solid #d3adf7;
}

.action-buttons {
  display: flex;
  justify-content: center;
  gap: 20px;
  margin-bottom: 30px;
}

.detail-card {
  margin-bottom: 20px;
  border-radius: 12px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 18px;
  font-weight: bold;
}

.model-comparison {
  padding: 10px 0;
}

.model-item {
  display: flex;
  align-items: center;
  margin-bottom: 20px;
  gap: 20px;
}

.model-name {
  width: 100px;
  font-weight: bold;
  color: #333;
}

.model-item :deep(.el-progress) {
  flex: 1;
}

.model-score {
  width: 80px;
  text-align: right;
  font-weight: bold;
  color: #666;
}

.segments-list {
  max-height: 500px;
  overflow-y: auto;
}

.segment-item {
  padding: 15px;
  margin-bottom: 15px;
  border-radius: 8px;
  border-left: 4px solid;
  background: #f8f9fa;
}

.segment-item.high-suspicious {
  border-left-color: #f5222d;
  background: #fff1f0;
}

.segment-item.medium-suspicious {
  border-left-color: #faad14;
  background: #fffbe6;
}

.segment-item.low-suspicious {
  border-left-color: #2c5aa0;
  background: #e6f7ff;
}

.segment-header {
  display: flex;
  align-items: center;
  gap: 15px;
  margin-bottom: 10px;
}

.segment-index {
  font-weight: bold;
  color: #333;
}

.segment-type {
  font-size: 12px;
  color: #999;
}

.segment-text {
  color: #666;
  line-height: 1.6;
  font-size: 14px;
}

.no-data {
  padding: 40px 0;
}

.disclaimer {
  margin-top: 30px;
}
</style>

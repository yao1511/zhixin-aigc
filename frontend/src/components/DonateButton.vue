<template>
  <div class="donate-container">
    <!-- 打赏按钮 -->
    <el-button
      type="danger"
      size="large"
      class="donate-btn"
      @click="showDonateDialog = true"
    >
      <el-icon><Money /></el-icon>
      <span>打赏支持</span>
    </el-button>

    <!-- 打赏弹窗 -->
    <el-dialog
      v-model="showDonateDialog"
      title="☕ 请作者喝杯咖啡"
      width="420px"
      center
      class="donate-dialog"
    >
      <div class="donate-content">
        <p class="donate-desc">感谢您的支持，您的打赏将用于：</p>
        <ul class="donate-usage">
          <li>🚀 服务器维护费用</li>
          <li>💡 功能持续开发</li>
          <li>☕ 给开发者买咖啡</li>
        </ul>

        <!-- 打赏金额选择 -->
        <div class="amount-section">
          <p class="section-title">选择金额</p>
          <div class="amount-options">
            <el-button
              v-for="amount in presetAmounts"
              :key="amount"
              :type="selectedAmount === amount ? 'danger' : 'default'"
              size="large"
              @click="selectedAmount = amount"
            >
              ¥{{ amount }}
            </el-button>
            <el-input
              v-model="customAmount"
              placeholder="自定义"
              size="large"
              class="custom-amount"
              @focus="selectedAmount = 0"
            >
              <template #prefix>¥</template>
            </el-input>
          </div>
        </div>

        <!-- 支付方式 -->
        <div class="payment-section">
          <p class="section-title">支付方式</p>
          <el-radio-group v-model="paymentMethod" size="large">
            <el-radio-button label="alipay">
              <el-icon><Wallet /></el-icon>
              支付宝
            </el-radio-button>
            <el-radio-button label="wechat">
              <el-icon><ChatDotRound /></el-icon>
              微信支付
            </el-radio-button>
          </el-radio-group>
        </div>

        <!-- 留言 -->
        <div class="message-section">
          <el-input
            v-model="donateMessage"
            type="textarea"
            :rows="2"
            placeholder="给开发者留个言（可选）"
            maxlength="100"
            show-word-limit
          />
        </div>

        <!-- 二维码区域 -->
        <div class="qrcode-section" v-if="finalAmount > 0">
          <div class="qrcode-placeholder">
            <el-icon size="48" color="#909399"><Picture /></el-icon>
            <p>请使用{{ paymentMethod === 'alipay' ? '支付宝' : '微信' }}扫码支付</p>
            <p class="amount-display">¥{{ finalAmount }}</p>
          </div>
          <p class="qrcode-tip">支付完成后将自动关闭窗口</p>
        </div>
      </div>

      <template #footer>
        <div class="dialog-footer">
          <el-button @click="showDonateDialog = false">取消</el-button>
          <el-button
            type="danger"
            size="large"
            :disabled="finalAmount <= 0"
            @click="handleDonate"
          >
            确认打赏 ¥{{ finalAmount }}
          </el-button>
        </div>
      </template>
    </el-dialog>

    <!-- 打赏成功提示 -->
    <el-dialog
      v-model="showSuccessDialog"
      title="🎉 打赏成功"
      width="360px"
      center
      :show-close="false"
    >
      <div class="success-content">
        <el-icon size="64" color="#67c23a"><CircleCheckFilled /></el-icon>
        <p class="success-text">感谢您的支持！</p>
        <p class="success-amount">¥{{ finalAmount }}</p>
        <p class="success-message">{{ donateMessage || '您的支持是我们前进的动力！' }}</p>
      </div>
      <template #footer>
        <el-button type="primary" size="large" @click="closeSuccessDialog">
          关闭
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { Money, Wallet, ChatDotRound, Picture, CircleCheckFilled } from '@element-plus/icons-vue'

export default {
  name: 'DonateButton',
  components: {
    Money,
    Wallet,
    ChatDotRound,
    Picture,
    CircleCheckFilled
  },
  setup() {
    const showDonateDialog = ref(false)
    const showSuccessDialog = ref(false)
    const selectedAmount = ref(1)
    const customAmount = ref('')
    const paymentMethod = ref('alipay')
    const donateMessage = ref('')

    const presetAmounts = [1, 5, 10, 20, 50]

    const finalAmount = computed(() => {
      if (selectedAmount.value > 0) {
        return selectedAmount.value
      }
      const custom = parseFloat(customAmount.value)
      return isNaN(custom) || custom < 1 ? 0 : custom
    })

    const handleDonate = async () => {
      try {
        // 这里可以调用后端接口记录打赏
        // await recordDonate({
        //   amount: finalAmount.value,
        //   paymentMethod: paymentMethod.value,
        //   message: donateMessage.value
        // })

        // 模拟支付成功
        setTimeout(() => {
          showDonateDialog.value = false
          showSuccessDialog.value = true
          ElMessage.success('感谢您的打赏支持！')
        }, 1000)
      } catch (error) {
        ElMessage.error('打赏失败，请重试')
      }
    }

    const closeSuccessDialog = () => {
      showSuccessDialog.value = false
      // 重置表单
      selectedAmount.value = 1
      customAmount.value = ''
      donateMessage.value = ''
    }

    return {
      showDonateDialog,
      showSuccessDialog,
      selectedAmount,
      customAmount,
      paymentMethod,
      donateMessage,
      presetAmounts,
      finalAmount,
      handleDonate,
      closeSuccessDialog
    }
  }
}
</script>

<style scoped>
.donate-container {
  display: inline-block;
}

.donate-btn {
  background: linear-gradient(135deg, #ff6b6b 0%, #ee5a5a 100%);
  border: none;
  padding: 12px 24px;
  font-size: 16px;
  border-radius: 25px;
  box-shadow: 0 4px 15px rgba(238, 90, 90, 0.3);
  transition: all 0.3s ease;
}

.donate-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(238, 90, 90, 0.4);
}

.donate-btn .el-icon {
  margin-right: 6px;
  font-size: 18px;
}

/* 弹窗样式 */
.donate-content {
  padding: 10px 0;
}

.donate-desc {
  color: #666;
  margin-bottom: 10px;
  font-size: 14px;
}

.donate-usage {
  list-style: none;
  padding: 0;
  margin: 0 0 20px 0;
  background: #f5f7fa;
  border-radius: 8px;
  padding: 15px;
}

.donate-usage li {
  color: #333;
  font-size: 14px;
  margin-bottom: 8px;
}

.donate-usage li:last-child {
  margin-bottom: 0;
}

.section-title {
  font-weight: 600;
  color: #333;
  margin-bottom: 12px;
  font-size: 15px;
}

.amount-section {
  margin-bottom: 20px;
}

.amount-options {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  align-items: center;
}

.amount-options .el-button {
  min-width: 70px;
}

.custom-amount {
  width: 100px;
}

.payment-section {
  margin-bottom: 20px;
}

.payment-section .el-radio-group {
  display: flex;
  width: 100%;
}

.payment-section .el-radio-button {
  flex: 1;
}

.payment-section .el-icon {
  margin-right: 4px;
  vertical-align: middle;
}

.message-section {
  margin-bottom: 20px;
}

.qrcode-section {
  text-align: center;
  padding: 20px;
  background: #f5f7fa;
  border-radius: 12px;
  margin-bottom: 15px;
}

.qrcode-placeholder {
  padding: 30px;
}

.qrcode-placeholder p {
  color: #666;
  margin-top: 10px;
  font-size: 14px;
}

.amount-display {
  font-size: 28px !important;
  font-weight: bold;
  color: #f56c6c !important;
  margin-top: 5px !important;
}

.qrcode-tip {
  color: #999;
  font-size: 12px;
  margin-top: 10px;
}

.dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}

/* 成功弹窗样式 */
.success-content {
  text-align: center;
  padding: 20px;
}

.success-text {
  font-size: 18px;
  font-weight: 600;
  color: #333;
  margin-top: 15px;
}

.success-amount {
  font-size: 32px;
  font-weight: bold;
  color: #f56c6c;
  margin: 10px 0;
}

.success-message {
  color: #666;
  font-size: 14px;
  margin-top: 10px;
}
</style>

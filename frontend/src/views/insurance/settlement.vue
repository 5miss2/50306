<template>
  <div class="settlement-page">
    <el-card>
      <template #header>
        <span>医保结算</span>
      </template>
      
      <el-steps :active="currentStep" align-center>
        <el-step title="选择药品/处方" />
        <el-step title="医保核验" />
        <el-step title="费用拆分" />
        <el-step title="完成结算" />
      </el-steps>
      
      <div class="step-content">
        <div v-if="currentStep === 0" class="step-0">
          <el-row :gutter="20">
            <el-col :span="16">
              <el-card class="drug-select-card">
                <template #header>
                  <div class="card-header">
                    <span>选择药品</span>
                    <el-input
                      v-model="drugSearchKeyword"
                      placeholder="搜索药品名称/编码"
                      style="width: 300px"
                      clearable
                      @clear="searchDrugs"
                      @keyup.enter="searchDrugs"
                    >
                      <template #append>
                        <el-button @click="searchDrugs">
                          <el-icon><Search /></el-icon>
                        </el-button>
                      </template>
                    </el-input>
                  </div>
                </template>
                
                <el-table
                  :data="drugList"
                  v-loading="drugLoading"
                  stripe
                  height="400"
                >
                  <el-table-column prop="drug_code" label="编码" width="100" />
                  <el-table-column prop="generic_name" label="药品名称" min-width="150" />
                  <el-table-column prop="specification" label="规格" width="100" />
                  <el-table-column prop="unit_price" label="单价" width="100">
                    <template #default="{ row }">
                      <span class="text-primary">¥{{ row.unit_price?.toFixed(2) }}</span>
                    </template>
                  </el-table-column>
                  <el-table-column prop="is_medical_insurance" label="医保" width="80">
                    <template #default="{ row }">
                      <el-tag :type="row.is_medical_insurance ? 'success' : 'info'" size="small">
                        {{ row.is_medical_insurance ? '是' : '否' }}
                      </el-tag>
                    </template>
                  </el-table-column>
                  <el-table-column label="数量" width="120">
                    <template #default="{ row }">
                      <el-input-number
                        v-model="row.quantity"
                        :min="1"
                        :max="99"
                        size="small"
                      />
                    </template>
                  </el-table-column>
                  <el-table-column label="操作" width="80">
                    <template #default="{ row }">
                      <el-button type="primary" link size="small" @click="addDrugToCart(row)">
                        添加
                      </el-button>
                    </template>
                  </el-table-column>
                </el-table>
                
                <el-pagination
                  v-model:current-page="drugPagination.currentPage"
                  v-model:page-size="drugPagination.pageSize"
                  :total="drugPagination.total"
                  :page-sizes="[10, 20]"
                  layout="prev, pager, next"
                  class="mt-20"
                  @size-change="searchDrugs"
                  @current-change="searchDrugs"
                />
              </el-card>
            </el-col>
            
            <el-col :span="8">
              <el-card>
                <template #header>
                  <div class="card-header">
                    <span>待结算列表</span>
                    <span class="item-count">共 {{ cartItems.length }} 项</span>
                  </div>
                </template>
                
                <div class="cart-list" v-if="cartItems.length > 0">
                  <div v-for="(item, index) in cartItems" :key="index" class="cart-item">
                    <div class="item-info">
                      <div class="item-name">{{ item.drug_name }}</div>
                      <div class="item-spec">{{ item.specification }}</div>
                    </div>
                    <div class="item-action">
                      <el-input-number
                        v-model="item.quantity"
                        :min="1"
                        :max="99"
                        size="small"
                        @change="calculateCartTotal"
                      />
                      <span class="item-price">¥{{ (item.unit_price * item.quantity).toFixed(2) }}</span>
                      <el-button type="danger" link size="small" @click="removeFromCart(index)">
                        <el-icon><Delete /></el-icon>
                      </el-button>
                    </div>
                  </div>
                </div>
                
                <div v-else class="empty-cart">
                  <el-icon size="48" color="#909399"><ShoppingCart /></el-icon>
                  <p>暂无药品</p>
                </div>
                
                <div class="cart-footer">
                  <div class="total-info">
                    <span>合计：</span>
                    <span class="total-amount">¥{{ cartTotal.toFixed(2) }}</span>
                  </div>
                  <el-button
                    type="primary"
                    :disabled="cartItems.length === 0"
                    @click="goToNextStep"
                  >
                    下一步
                  </el-button>
                </div>
              </el-card>
            </el-col>
          </el-row>
          
          <el-card class="prescription-card mt-20">
            <template #header>
              <span>或选择处方</span>
            </template>
            
            <el-form :inline="true" :model="prescriptionSearchForm" class="search-form">
              <el-form-item label="处方编号">
                <el-input
                  v-model="prescriptionSearchForm.keyword"
                  placeholder="请输入处方编号"
                  clearable
                />
              </el-form-item>
              <el-form-item>
                <el-button type="primary" @click="searchPrescriptions">搜索</el-button>
              </el-form-item>
            </el-form>
            
            <el-table :data="prescriptionList" v-loading="prescriptionLoading">
              <el-table-column prop="prescription_number" label="处方编号" width="180" />
              <el-table-column prop="patient_name" label="患者姓名" width="100" />
              <el-table-column prop="diagnosis" label="诊断" min-width="150" />
              <el-table-column prop="doctor_name" label="医生" width="100" />
              <el-table-column prop="status" label="状态" width="100">
                <template #default="{ row }">
                  <el-tag :type="row.status === 'approved' ? 'success' : 'warning'" size="small">
                    {{ row.status === 'approved' ? '已审核' : '待审核' }}
                  </el-tag>
                </template>
              </el-table-column>
              <el-table-column label="操作" width="150">
                <template #default="{ row }">
                  <el-button
                    type="primary"
                    link
                    size="small"
                    :disabled="row.status !== 'approved' || row.settlement_id"
                    @click="usePrescription(row)"
                  >
                    选择该处方
                  </el-button>
                </template>
              </el-table-column>
            </el-table>
          </el-card>
        </div>
        
        <div v-if="currentStep === 1" class="step-1">
          <el-card>
            <template #header>
              <span>医保卡核验</span>
            </template>
            
            <el-form :model="cardForm" label-width="120px" style="max-width: 600px; margin: 0 auto;">
              <el-form-item label="医保卡卡号" prop="card_number">
                <el-input
                  v-model="cardForm.card_number"
                  placeholder="请输入或刷卡读取医保卡卡号"
                  size="large"
                />
              </el-form-item>
              <el-form-item label="持卡人姓名">
                <el-input
                  v-model="cardForm.holder_name"
                  placeholder="请输入持卡人姓名（可选）"
                  size="large"
                />
              </el-form-item>
              <el-form-item>
                <el-button
                  type="primary"
                  size="large"
                  :loading="verifyLoading"
                  @click="verifyCard"
                >
                  核验医保卡
                </el-button>
              </el-form-item>
            </el-form>
            
            <div v-if="cardInfo" class="card-info">
              <el-divider>核验结果</el-divider>
              <el-descriptions :column="2" border>
                <el-descriptions-item label="卡号">{{ cardInfo.card_number }}</el-descriptions-item>
                <el-descriptions-item label="持卡人">{{ cardInfo.holder_name }}</el-descriptions-item>
                <el-descriptions-item label="医保类型">{{ cardInfo.insurance_type }}</el-descriptions-item>
                <el-descriptions-item label="参保地区">{{ cardInfo.insurance_area }}</el-descriptions-item>
                <el-descriptions-item label="账户余额">
                  <span class="text-primary">¥{{ cardInfo.balance?.toFixed(2) }}</span>
                </el-descriptions-item>
                <el-descriptions-item label="年度限额">
                  ¥{{ cardInfo.annual_limit?.toFixed(2) }}
                </el-descriptions-item>
              </el-descriptions>
              
              <div class="step-actions">
                <el-button @click="goToPrevStep">上一步</el-button>
                <el-button type="primary" @click="goToNextStep">下一步</el-button>
              </div>
            </div>
          </el-card>
        </div>
        
        <div v-if="currentStep === 2" class="step-2">
          <el-card>
            <template #header>
              <span>费用拆分</span>
            </template>
            
            <el-table :data="splitResult?.split_details || []" stripe>
              <el-table-column prop="drug_name" label="药品名称" min-width="150" />
              <el-table-column prop="quantity" label="数量" width="80" />
              <el-table-column prop="unit_price" label="单价" width="100">
                <template #default="{ row }">
                  ¥{{ row.unit_price?.toFixed(2) }}
                </template>
              </el-table-column>
              <el-table-column prop="total_amount" label="小计" width="120">
                <template #default="{ row }">
                  ¥{{ row.total_amount?.toFixed(2) }}
                </template>
              </el-table-column>
              <el-table-column prop="is_medical_insurance" label="医保" width="80">
                <template #default="{ row }">
                  <el-tag :type="row.is_medical_insurance ? 'success' : 'info'" size="small">
                    {{ row.is_medical_insurance ? '是' : '否' }}
                  </el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="insurance_ratio" label="报销比例" width="100">
                <template #default="{ row }">
                  {{ (row.insurance_ratio * 100).toFixed(0) }}%
                </template>
              </el-table-column>
              <el-table-column prop="insurance_payment" label="医保支付" width="120">
                <template #default="{ row }">
                  <span class="text-success">¥{{ row.insurance_payment?.toFixed(2) }}</span>
                </template>
              </el-table-column>
              <el-table-column prop="personal_payment" label="个人支付" width="120">
                <template #default="{ row }">
                  <span class="text-warning">¥{{ row.personal_payment?.toFixed(2) }}</span>
                </template>
              </el-table-column>
            </el-table>
            
            <el-row :gutter="20" class="summary-row">
              <el-col :span="8">
                <el-card class="summary-card">
                  <div class="summary-label">总金额</div>
                  <div class="summary-value">¥{{ splitResult?.total_amount?.toFixed(2) || '0.00' }}</div>
                </el-card>
              </el-col>
              <el-col :span="8">
                <el-card class="summary-card insurance-card">
                  <div class="summary-label">医保支付</div>
                  <div class="summary-value">¥{{ splitResult?.insurance_payment?.toFixed(2) || '0.00' }}</div>
                </el-card>
              </el-col>
              <el-col :span="8">
                <el-card class="summary-card personal-card">
                  <div class="summary-label">个人支付</div>
                  <div class="summary-value">¥{{ splitResult?.personal_payment?.toFixed(2) || '0.00' }}</div>
                </el-card>
              </el-col>
            </el-row>
            
            <el-form label-width="120px" style="max-width: 400px; margin-top: 20px;">
              <el-form-item label="优惠金额">
                <el-input-number
                  v-model="settlementForm.discount_amount"
                  :precision="2"
                  :min="0"
                  placeholder="请输入优惠金额"
                />
              </el-form-item>
              <el-form-item label="支付方式">
                <el-select v-model="settlementForm.payment_method" placeholder="请选择支付方式" style="width: 200px;">
                  <el-option label="医保卡" value="insurance_card" />
                  <el-option label="现金" value="cash" />
                  <el-option label="微信支付" value="wechat" />
                  <el-option label="支付宝" value="alipay" />
                </el-select>
              </el-form-item>
            </el-form>
            
            <div class="step-actions">
              <el-button @click="goToPrevStep">上一步</el-button>
              <el-button type="primary" :loading="settlementLoading" @click="confirmSettlement">
                确认结算
              </el-button>
            </div>
          </el-card>
        </div>
        
        <div v-if="currentStep === 3" class="step-3">
          <div class="success-section">
            <el-icon size="80" color="#67c23a"><CircleCheck /></el-icon>
            <h2>结算成功</h2>
            <p class="success-message">医保结算已完成，请核对以下信息</p>
          </div>
          
          <el-card>
            <template #header>
              <span>结算详情</span>
            </template>
            
            <el-descriptions :column="2" border>
              <el-descriptions-item label="结算单号">{{ settlementResult?.settlement_number }}</el-descriptions-item>
              <el-descriptions-item label="结算时间">{{ settlementTime }}</el-descriptions-item>
              <el-descriptions-item label="患者姓名">{{ cardInfo?.holder_name }}</el-descriptions-item>
              <el-descriptions-item label="医保卡号">{{ cardInfo?.card_number }}</el-descriptions-item>
              <el-descriptions-item label="总金额">
                <span>¥{{ settlementResult?.total_amount?.toFixed(2) }}</span>
              </el-descriptions-item>
              <el-descriptions-item label="医保支付">
                <span class="text-success">¥{{ settlementResult?.insurance_payment?.toFixed(2) }}</span>
              </el-descriptions-item>
              <el-descriptions-item label="个人支付">
                <span class="text-warning">¥{{ settlementResult?.personal_payment?.toFixed(2) }}</span>
              </el-descriptions-item>
              <el-descriptions-item label="实付金额">
                <span class="text-primary text-lg">¥{{ settlementResult?.actual_payment?.toFixed(2) }}</span>
              </el-descriptions-item>
            </el-descriptions>
          </el-card>
          
          <div class="step-actions">
            <el-button type="primary" @click="resetSettlement">继续结算</el-button>
            <el-button @click="goToHistory">查看历史记录</el-button>
          </div>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getDrugsApi, getPrescriptionsApi, verifyCardApi, calculateSettlementApi, createSettlementApi } from '@/api'
import dayjs from 'dayjs'

const router = useRouter()

const currentStep = ref(0)
const drugLoading = ref(false)
const prescriptionLoading = ref(false)
const verifyLoading = ref(false)
const settlementLoading = ref(false)

const drugSearchKeyword = ref('')
const drugPagination = reactive({
  currentPage: 1,
  pageSize: 10,
  total: 0
})
const drugList = ref([])

const cartItems = ref([])
const cartTotal = computed(() => {
  return cartItems.value.reduce((sum, item) => sum + item.unit_price * item.quantity, 0)
})

const prescriptionSearchForm = reactive({
  keyword: ''
})
const prescriptionList = ref([])

const cardForm = reactive({
  card_number: '',
  holder_name: ''
})
const cardInfo = ref(null)

const splitResult = ref(null)
const settlementForm = reactive({
  discount_amount: 0,
  payment_method: 'insurance_card'
})

const settlementResult = ref(null)
const settlementTime = ref('')

const selectedPrescription = ref(null)

const searchDrugs = async () => {
  drugLoading.value = true
  try {
    const params = {
      page: drugPagination.currentPage,
      per_page: drugPagination.pageSize
    }
    if (drugSearchKeyword.value) {
      params.keyword = drugSearchKeyword.value
    }
    
    const res = await getDrugsApi(params)
    drugList.value = res.drugs?.map(drug => ({
      ...drug,
      quantity: 1
    })) || []
    drugPagination.total = res.total || 0
  } catch (error) {
    console.error('搜索药品失败:', error)
  } finally {
    drugLoading.value = false
  }
}

const addDrugToCart = (drug) => {
  const existingIndex = cartItems.value.findIndex(item => item.drug_id === drug.id)
  
  if (existingIndex >= 0) {
    cartItems.value[existingIndex].quantity += drug.quantity
  } else {
    cartItems.value.push({
      drug_id: drug.id,
      drug_name: drug.generic_name,
      specification: drug.specification,
      unit_price: drug.unit_price,
      quantity: drug.quantity,
      is_medical_insurance: drug.is_medical_insurance
    })
  }
  
  calculateCartTotal()
  ElMessage.success('已添加到待结算列表')
}

const removeFromCart = (index) => {
  cartItems.value.splice(index, 1)
  calculateCartTotal()
}

const calculateCartTotal = () => {
  // 自动触发计算属性
}

const searchPrescriptions = async () => {
  prescriptionLoading.value = true
  try {
    const params = {
      page: 1,
      per_page: 10
    }
    if (prescriptionSearchForm.keyword) {
      params.keyword = prescriptionSearchForm.keyword
    }
    
    const res = await getPrescriptionsApi(params)
    prescriptionList.value = res.prescriptions || []
  } catch (error) {
    console.error('搜索处方失败:', error)
  } finally {
    prescriptionLoading.value = false
  }
}

const usePrescription = async (prescription) => {
  selectedPrescription.value = prescription
  
  try {
    const res = await getPrescriptionsApi({})
  } catch (error) {
    console.error('获取处方详情失败:', error)
  }
  
  ElMessage.success('已选择处方')
}

const verifyCard = async () => {
  if (!cardForm.card_number) {
    ElMessage.warning('请输入医保卡卡号')
    return
  }
  
  verifyLoading.value = true
  try {
    const res = await verifyCardApi({
      card_number: cardForm.card_number,
      holder_name: cardForm.holder_name
    })
    
    if (res.valid) {
      cardInfo.value = res.card
      ElMessage.success('医保卡核验通过')
    } else {
      ElMessage.error(res.message || '医保卡核验失败')
    }
  } catch (error) {
    console.error('核验医保卡失败:', error)
  } finally {
    verifyLoading.value = false
  }
}

const goToPrevStep = () => {
  currentStep.value--
}

const goToNextStep = async () => {
  if (currentStep.value === 0) {
    if (cartItems.value.length === 0) {
      ElMessage.warning('请选择药品或处方')
      return
    }
    currentStep.value++
  } else if (currentStep.value === 1) {
    if (!cardInfo.value) {
      ElMessage.warning('请先核验医保卡')
      return
    }
    
    try {
      const items = cartItems.value.map(item => ({
        drug_id: item.drug_id,
        quantity: item.quantity,
        unit_price: item.unit_price
      }))
      
      splitResult.value = await calculateSettlementApi({
        card_number: cardForm.card_number,
        items: items
      })
      
      currentStep.value++
    } catch (error) {
      console.error('计算费用拆分失败:', error)
    }
  }
}

const confirmSettlement = async () => {
  settlementLoading.value = true
  try {
    const items = cartItems.value.map(item => ({
      drug_id: item.drug_id,
      quantity: item.quantity,
      unit_price: item.unit_price
    }))
    
    settlementResult.value = await createSettlementApi({
      card_number: cardForm.card_number,
      items: items,
      discount_amount: settlementForm.discount_amount,
      payment_method: settlementForm.payment_method
    })
    
    settlementTime.value = dayjs().format('YYYY-MM-DD HH:mm:ss')
    currentStep.value++
  } catch (error) {
    console.error('结算失败:', error)
  } finally {
    settlementLoading.value = false
  }
}

const resetSettlement = () => {
  currentStep.value = 0
  cartItems.value = []
  cardInfo.value = null
  splitResult.value = null
  settlementResult.value = null
  cardForm.card_number = ''
  cardForm.holder_name = ''
  settlementForm.discount_amount = 0
  settlementForm.payment_method = 'insurance_card'
}

const goToHistory = () => {
  router.push('/insurance/history')
}

onMounted(() => {
  searchDrugs()
})
</script>

<style lang="scss" scoped>
.settlement-page {
  .step-content {
    margin-top: 30px;
  }
  
  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  
  .drug-select-card {
    .empty-drugs {
      text-align: center;
      padding: 40px;
      color: #909399;
    }
  }
  
  .cart-list {
    max-height: 300px;
    overflow-y: auto;
    
    .cart-item {
      padding: 12px 0;
      border-bottom: 1px solid #ebeef5;
      display: flex;
      justify-content: space-between;
      align-items: center;
      
      &:last-child {
        border-bottom: none;
      }
      
      .item-info {
        .item-name {
          font-weight: 500;
        }
        .item-spec {
          font-size: 12px;
          color: #909399;
          margin-top: 4px;
        }
      }
      
      .item-action {
        display: flex;
        align-items: center;
        gap: 10px;
        
        .item-price {
          font-weight: bold;
          color: #409eff;
        }
      }
    }
  }
  
  .empty-cart {
    text-align: center;
    padding: 40px;
    color: #909399;
  }
  
  .cart-footer {
    margin-top: 20px;
    padding-top: 15px;
    border-top: 1px solid #ebeef5;
    display: flex;
    justify-content: space-between;
    align-items: center;
    
    .total-info {
      .total-amount {
        font-size: 20px;
        font-weight: bold;
        color: #f56c6c;
      }
    }
  }
  
  .prescription-card {
    .search-form {
      margin-bottom: 15px;
    }
  }
  
  .card-info {
    margin-top: 30px;
  }
  
  .summary-row {
    margin-top: 20px;
    
    .summary-card {
      text-align: center;
      padding: 20px;
      
      .summary-label {
        color: #909399;
        font-size: 14px;
      }
      
      .summary-value {
        font-size: 28px;
        font-weight: bold;
        margin-top: 10px;
      }
      
      &.insurance-card {
        .summary-value {
          color: #67c23a;
        }
      }
      
      &.personal-card {
        .summary-value {
          color: #e6a23c;
        }
      }
    }
  }
  
  .step-actions {
    margin-top: 30px;
    text-align: center;
  }
  
  .success-section {
    text-align: center;
    margin-bottom: 30px;
    
    h2 {
      margin: 20px 0 10px;
      color: #67c23a;
    }
    
    .success-message {
      color: #909399;
    }
  }
  
  .text-lg {
    font-size: 18px;
  }
}
</style>

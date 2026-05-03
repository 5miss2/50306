<template>
  <div class="dashboard-container">
    <el-row :gutter="20" class="mb-20">
      <el-col :span="6">
        <el-card class="stat-card today-card">
          <div class="stat-content">
            <div class="stat-icon today-icon">
              <el-icon size="40"><Money /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">¥{{ dashboardData.today?.amount || 0 }}</div>
              <div class="stat-label">今日销售额</div>
            </div>
          </div>
          <div class="stat-footer">
            <span v-if="dashboardData.comparison">
              <el-icon v-if="dashboardData.comparison.yesterday_amount > 0 && dashboardData.today?.amount >= dashboardData.comparison.yesterday_amount">
                <TrendCharts class="trend-up" />
              </el-icon>
              <el-icon v-else>
                <TrendCharts class="trend-down" />
              </el-icon>
              较昨日
            </span>
          </div>
        </el-card>
      </el-card>
      
      <el-col :span="6">
        <el-card class="stat-card transactions-card">
          <div class="stat-content">
            <div class="stat-icon transactions-icon">
              <el-icon size="40"><Tickets /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ dashboardData.today?.transactions || 0 }}</div>
              <div class="stat-label">今日交易笔数</div>
            </div>
          </div>
          <div class="stat-footer">
            <span>医保结算: {{ dashboardData.today?.insurance || 0 }} 笔</span>
          </div>
        </el-card>
      </el-card>
      
      <el-col :span="6">
        <el-card class="stat-card pending-card">
          <div class="stat-content">
            <div class="stat-icon pending-icon">
              <el-icon size="40"><Document /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ dashboardData.pending?.pending_prescriptions || 0 }}</div>
              <div class="stat-label">待审核处方</div>
            </div>
          </div>
          <div class="stat-footer">
            <span class="text-warning">需要及时审核</span>
          </div>
        </el-card>
      </el-col>
      
      <el-col :span="6">
        <el-card class="stat-card stock-card">
          <div class="stat-content">
            <div class="stat-icon stock-icon">
              <el-icon size="40"><Warning /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ dashboardData.pending?.low_stock_items || 0 }}</div>
              <div class="stat-label">库存预警</div>
            </div>
          </div>
          <div class="stat-footer">
            <span class="text-danger">需要及时补货</span>
          </div>
        </el-card>
      </el-col>
    </el-row>
    
    <el-row :gutter="20" class="mb-20">
      <el-col :span="16">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>销售趋势</span>
              <el-radio-group v-model="chartPeriod" size="small">
                <el-radio-button label="week">本周</el-radio-button>
                <el-radio-button label="month">本月</el-radio-button>
              </el-radio-group>
            </div>
          </template>
          <div ref="salesChartRef" class="chart-container"></div>
        </el-card>
      </el-col>
      
      <el-col :span="8">
        <el-card>
          <template #header>
          <span>医保支付占比</span>
          </template>
          <div ref="insuranceChartRef" class="chart-container"></div>
        </el-card>
      </el-col>
    </el-row>
    
    <el-row :gutter="20">
      <el-col :span="12">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>最近结算记录</span>
              <el-button type="primary" link @click="goToHistory">查看全部</el-button>
            </div>
          </template>
          <el-table :data="recentSettlements" v-loading="loading">
            <el-table-column prop="settlement_number" label="结算单号" width="180" />
            <el-table-column prop="holder_name" label="患者姓名" width="100" />
            <el-table-column prop="insurance_type" label="医保类型" width="100">
              <template #default="{ row }">
                <el-tag size="small">{{ row.insurance_type }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="total_amount" label="总金额" width="100">
              <template #default="{ row }">
                <span class="text-primary">¥{{ row.total_amount?.toFixed(2) || '0.00' }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="status" label="状态" width="80">
              <template #default="{ row }">
                <el-tag type="success" size="small">已完成</el-tag>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
      
      <el-col :span="12">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>库存预警</span>
              <el-button type="primary" link @click="goToInventory">查看全部</el-button>
            </div>
          </template>
          <el-table :data="lowStockItems" v-loading="loading">
            <el-table-column prop="drug_name" label="药品名称" />
            <el-table-column prop="specification" label="规格" width="120" />
            <el-table-column prop="batch_number" label="批次" width="120" />
            <el-table-column prop="quantity" label="当前库存" width="100">
              <template #default="{ row }">
                <span class="text-danger">{{ row.quantity }} {{ row.unit }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="min_stock" label="最低库存" width="100" />
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, watch, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import * as echarts from 'echarts'
import { getDashboardDataApi, getSettlementsApi, getInventoryApi } from '@/api/reports'
import dayjs from 'dayjs'

const router = useRouter()

const loading = ref(false)
const chartPeriod = ref('week')
const salesChartRef = ref(null)
const insuranceChartRef = ref(null)

const dashboardData = reactive({
  today: {
    amount: 0,
    transactions: 0,
    insurance: 0
  },
  comparison: {
    yesterday_amount: 0,
    week_amount: 0,
    month_amount: 0
  },
  pending: {
    pending_prescriptions: 0,
    low_stock_items: 0
  }
})

const recentSettlements = ref([])
const lowStockItems = ref([])

let salesChart = null
let insuranceChart = null

const fetchDashboardData = async () => {
  loading.value = true
  try {
    const res = await getDashboardDataApi()
    Object.assign(dashboardData, res)
  } catch (error) {
    console.error('获取数据失败:', error)
  } finally {
    loading.value = false
  }
}

const fetchRecentSettlements = async () => {
  try {
    const res = await getSettlementsApi({ page: 1, per_page: 5 })
    recentSettlements.value = res.settlements || []
  } catch (error) {
    console.error('获取结算记录失败:', error)
  }
}

const fetchLowStockItems = async () => {
  try {
    const res = await getInventoryApi({ page: 1, per_page: 5, is_low_stock: 'true' })
    lowStockItems.value = res.inventory || []
  } catch (error) {
    console.error('获取库存预警失败:', error)
  }
}

const initSalesChart = () => {
  if (!salesChartRef.value) return
  
  salesChart = echarts.init(salesChartRef.value)
  
  const option = {
    tooltip: {
      trigger: 'axis'
    },
    legend: {
      data: ['销售额', '交易笔数']
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: generateChartData(chartPeriod.value).dates
    },
    yAxis: [
      {
        type: 'value',
        name: '金额(元)',
        position: 'left'
      },
      {
        type: 'value',
        name: '笔数',
        position: 'right'
      }
    ],
    series: [
      {
        name: '销售额',
        type: 'line',
        smooth: true,
        areaStyle: {
          opacity: 0.3
        },
        data: generateChartData(chartPeriod.value).amounts
      },
      {
        name: '交易笔数',
        type: 'line',
        smooth: true,
        yAxisIndex: 1,
        data: generateChartData(chartPeriod.value).transactions
      }
    ]
  }
  
  salesChart.setOption(option)
}

const initInsuranceChart = () => {
  if (!insuranceChartRef.value) return
  
  insuranceChart = echarts.init(insuranceChartRef.value)
  
  const option = {
    tooltip: {
      trigger: 'item'
    },
    legend: {
      orient: 'vertical',
      left: 'left'
    },
    series: [
      {
        name: '支付方式',
        type: 'pie',
        radius: ['40%', '70%'],
        avoidLabelOverlap: false,
        itemStyle: {
          borderRadius: 10,
          borderColor: '#fff',
          borderWidth: 2
        },
        label: {
          show: true,
          formatter: '{b}: {c} ({d}%)'
        },
        emphasis: {
          label: {
            show: true,
            fontSize: 16,
            fontWeight: 'bold'
          }
        },
        labelLine: {
          show: true
        },
        data: [
          { value: dashboardData.today?.insurance || 1000, name: '医保支付' },
          { value: dashboardData.today?.amount - dashboardData.today?.insurance || 500, name: '个人支付' }
        ]
      }
    ]
  }
  
  insuranceChart.setOption(option)
}

const generateChartData = (period) => {
  const dates = []
  const amounts = []
  const transactions = []
  
  let count = period === 'week' ? 7 : 30
  
  for (let i = count - 1; i >= 0; i--) {
    const date = dayjs().subtract(i, 'day').format('MM-DD')
    dates.push(date)
    amounts.push(Math.floor(Math.random() * 5000 + 1000))
    transactions.push(Math.floor(Math.random() * 50 + 10))
  }
  
  return { dates, amounts, transactions }
}

const goToHistory = () => {
  router.push('/insurance/history')
}

const goToInventory = () => {
  router.push('/inventory/list')
}

watch(chartPeriod, () => {
  nextTick(() => {
    initSalesChart()
  })
})

onMounted(() => {
  fetchDashboardData()
  fetchRecentSettlements()
  fetchLowStockItems()
  
  nextTick(() => {
    initSalesChart()
    initInsuranceChart()
  })
})
</script>

<style lang="scss" scoped>
.dashboard-container {
  .stat-card {
    height: 120px;
    
    .stat-content {
      display: flex;
      align-items: center;
      
      .stat-icon {
        width: 70px;
        height: 70px;
        border-radius: 8px;
        display: flex;
        align-items: center;
        justify-content: center;
        color: #fff;
      }
      
      .stat-info {
        margin-left: 20px;
        
        .stat-value {
          font-size: 28px;
          font-weight: bold;
          color: #303133;
        }
        
        .stat-label {
          font-size: 14px;
          color: #909399;
          margin-top: 4px;
        }
      }
    }
    
    .stat-footer {
      margin-top: 12px;
      padding-top: 12px;
      border-top: 1px solid #ebeef5;
      font-size: 12px;
      color: #909399;
      
      .trend-up {
        color: #67c23a;
      }
      
      .trend-down {
        color: #f56c6c;
      }
    }
    
    &.today-card .stat-icon {
      background: linear-gradient(135deg, #409eff, #66b1ff);
    }
    
    &.transactions-card .stat-icon {
      background: linear-gradient(135deg, #67c23a, #85ce61);
    }
    
    &.pending-card .stat-icon {
      background: linear-gradient(135deg, #e6a23c, #ebb563);
    }
    
    &.stock-card .stat-icon {
      background: linear-gradient(135deg, #f56c6c, #f78989);
    }
  }
  
  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  
  .chart-container {
    width: 100%;
    height: 300px;
  }
}
</style>

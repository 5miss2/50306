<template>
  <div class="inventory-check">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>库存盘点</span>
          <el-button type="primary" @click="handleCreateCheck">
            <el-icon><Plus /></el-icon>
            新建盘点
          </el-button>
        </div>
      </template>
      
      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="状态">
          <el-select v-model="searchForm.status" placeholder="全部" clearable>
            <el-option label="草稿" value="draft" />
            <el-option label="进行中" value="in_progress" />
            <el-option label="已完成" value="completed" />
          </el-select>
        </el-form-item>
        <el-form-item label="日期范围">
          <el-date-picker
            v-model="dateRange"
            type="daterange"
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            value-format="YYYY-MM-DD"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">搜索</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
      
      <el-table :data="tableData" v-loading="loading" stripe>
        <el-table-column prop="check_number" label="盘点单号" width="180" />
        <el-table-column prop="check_date" label="盘点日期" width="180">
          <template #default="{ row }">
            {{ formatDateTime(row.check_date) }}
          </template>
        </el-table-column>
        <el-table-column prop="warehouse" label="仓库" width="120">
          <template #default="{ row }">
            {{ row.warehouse || '全部仓库' }}
          </template>
        </el-table-column>
        <el-table-column prop="check_type" label="盘点类型" width="100">
          <template #default="{ row }">
            <el-tag size="small">
              {{ row.check_type === 'full' ? '全盘' : '抽盘' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="total_items" label="盘点品种" width="100" />
        <el-table-column prop="abnormal_items" label="异常品种" width="100">
          <template #default="{ row }">
            <span v-if="row.abnormal_items > 0" class="text-danger">{{ row.abnormal_items }}</span>
            <span v-else>{{ row.abnormal_items }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="total_profit" label="盘盈金额" width="120" align="right">
          <template #default="{ row }">
            <span v-if="row.total_profit > 0" class="text-success">+¥{{ row.total_profit.toFixed(2) }}</span>
            <span v-else>¥0.00</span>
          </template>
        </el-table-column>
        <el-table-column prop="total_loss" label="盘亏金额" width="120" align="right">
          <template #default="{ row }">
            <span v-if="row.total_loss > 0" class="text-danger">-¥{{ row.total_loss.toFixed(2) }}</span>
            <span v-else>¥0.00</span>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)" size="small">
              {{ getStatusLabel(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="operator_name" label="操作人" width="100" />
        <el-table-column prop="created_at" label="创建时间" width="180">
          <template #default="{ row }">
            {{ formatDateTime(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="handleView(row)">查看</el-button>
            <el-button type="info" link size="small" @click="handlePrint(row)">打印</el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <el-pagination
        v-model:current-page="pagination.currentPage"
        v-model:page-size="pagination.pageSize"
        :total="pagination.total"
        :page-sizes="[10, 20, 50, 100]"
        layout="total, sizes, prev, pager, next, jumper"
        class="mt-20"
        @size-change="fetchData"
        @current-change="fetchData"
      />
    </el-card>
    
    <el-dialog v-model="detailDialogVisible" title="盘点详情" width="90%" top="5vh">
      <el-descriptions :column="4" border class="mb-20">
        <el-descriptions-item label="盘点单号">{{ detailForm.check_number }}</el-descriptions-item>
        <el-descriptions-item label="盘点日期">
          {{ formatDateTime(detailForm.check_date) }}
        </el-descriptions-item>
        <el-descriptions-item label="仓库">{{ detailForm.warehouse || '全部仓库' }}</el-descriptions-item>
        <el-descriptions-item label="盘点类型">
          {{ detailForm.check_type === 'full' ? '全盘' : '抽盘' }}
        </el-descriptions-item>
        <el-descriptions-item label="盘点品种">{{ detailForm.total_items }}</el-descriptions-item>
        <el-descriptions-item label="异常品种">{{ detailForm.abnormal_items }}</el-descriptions-item>
        <el-descriptions-item label="盘盈金额">
          <span class="text-success">+¥{{ detailForm.total_profit?.toFixed(2) || '0.00' }}</span>
        </el-descriptions-item>
        <el-descriptions-item label="盘亏金额">
          <span class="text-danger">-¥{{ detailForm.total_loss?.toFixed(2) || '0.00' }}</span>
        </el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="getStatusType(detailForm.status)" size="small">
            {{ getStatusLabel(detailForm.status) }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="操作人">{{ detailForm.operator_name }}</el-descriptions-item>
        <el-descriptions-item label="备注" :span="2">{{ detailForm.remark || '-' }}</el-descriptions-item>
      </el-descriptions>
      
      <el-divider>盘点明细</el-divider>
      
      <el-table :data="detailForm.items || []" stripe max-height="400">
        <el-table-column prop="drug_name" label="药品名称" min-width="150" />
        <el-table-column prop="specification" label="规格" width="120" />
        <el-table-column prop="batch_number" label="批次号" width="130" />
        <el-table-column prop="warehouse" label="仓库" width="100" />
        <el-table-column prop="system_quantity" label="系统数量" width="100" align="right" />
        <el-table-column prop="actual_quantity" label="实际数量" width="100" align="right" />
        <el-table-column prop="difference_quantity" label="差异数量" width="100" align="right">
          <template #default="{ row }">
            <span :class="{
              'text-success': row.difference_quantity > 0,
              'text-danger': row.difference_quantity < 0
            }">
              {{ row.difference_quantity > 0 ? '+' : '' }}{{ row.difference_quantity }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="difference_amount" label="差异金额" width="120" align="right">
          <template #default="{ row }">
            <span v-if="row.difference_amount > 0" class="text-success">
              +¥{{ row.difference_amount.toFixed(2) }}
            </span>
            <span v-else-if="row.difference_amount < 0" class="text-danger">
              ¥{{ row.difference_amount.toFixed(2) }}
            </span>
            <span v-else>¥0.00</span>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="80">
          <template #default="{ row }">
            <el-tag :type="row.status === 'normal' ? 'success' : 'warning'" size="small">
              {{ row.status === 'normal' ? '正常' : '异常' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="remark" label="备注" width="120">
          <template #default="{ row }">
            {{ row.remark || '-' }}
          </template>
        </el-table-column>
      </el-table>
    </el-dialog>
    
    <el-dialog v-model="createDialogVisible" title="新建盘点" width="500px" :close-on-click-modal="false">
      <el-form ref="createFormRef" :model="createForm" :rules="createFormRules" label-width="100px">
        <el-form-item label="盘点类型" prop="check_type">
          <el-select v-model="createForm.check_type" placeholder="请选择盘点类型" style="width: 100%">
            <el-option label="全盘" value="full" />
            <el-option label="抽盘" value="partial" />
          </el-select>
        </el-form-item>
        <el-form-item label="仓库">
          <el-input v-model="createForm.warehouse" placeholder="请输入仓库（可选）" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input
            v-model="createForm.remark"
            type="textarea"
            :rows="3"
            placeholder="请输入备注（可选）"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="createDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitLoading" @click="handleSubmitCreate">开始盘点</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getInventoryChecksApi, getInventoryCheckDetailApi } from '@/api/inventory'
import dayjs from 'dayjs'

const loading = ref(false)
const submitLoading = ref(false)

const detailDialogVisible = ref(false)
const createDialogVisible = ref(false)
const createFormRef = ref(null)

const searchForm = reactive({
  status: null
})

const dateRange = ref([])

const pagination = reactive({
  currentPage: 1,
  pageSize: 20,
  total: 0
})

const tableData = ref([])

const detailForm = reactive({
  check_number: '',
  check_date: '',
  warehouse: '',
  check_type: 'full',
  total_items: 0,
  abnormal_items: 0,
  total_profit: 0,
  total_loss: 0,
  status: 'draft',
  operator_name: '',
  remark: '',
  items: []
})

const createForm = reactive({
  check_type: 'full',
  warehouse: '',
  remark: ''
})

const createFormRules = {
  check_type: [
    { required: true, message: '请选择盘点类型', trigger: 'change' }
  ]
}

const getStatusType = (status) => {
  const types = {
    'draft': 'info',
    'in_progress': 'warning',
    'completed': 'success'
  }
  return types[status] || 'info'
}

const getStatusLabel = (status) => {
  const labels = {
    'draft': '草稿',
    'in_progress': '进行中',
    'completed': '已完成'
  }
  return labels[status] || status
}

const formatDateTime = (dateStr) => {
  if (!dateStr) return '-'
  return dayjs(dateStr).format('YYYY-MM-DD HH:mm:ss')
}

const fetchData = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.currentPage,
      per_page: pagination.pageSize
    }
    
    if (searchForm.status) {
      params.status = searchForm.status
    }
    
    if (dateRange.value && dateRange.value.length === 2) {
      params.start_date = dateRange.value[0]
      params.end_date = dateRange.value[1]
    }
    
    const res = await getInventoryChecksApi(params)
    tableData.value = res.checks || []
    pagination.total = res.total || 0
  } catch (error) {
    console.error('获取盘点记录失败:', error)
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  pagination.currentPage = 1
  fetchData()
}

const handleReset = () => {
  searchForm.status = null
  dateRange.value = []
  pagination.currentPage = 1
  fetchData()
}

const handleCreateCheck = () => {
  createForm.check_type = 'full'
  createForm.warehouse = ''
  createForm.remark = ''
  createDialogVisible.value = true
}

const handleSubmitCreate = async () => {
  ElMessage.info('请先确保数据库已初始化，该功能需要后端完整支持')
  createDialogVisible.value = false
}

const handleView = async (row) => {
  try {
    const res = await getInventoryCheckDetailApi(row.id)
    Object.assign(detailForm, res)
    detailDialogVisible.value = true
  } catch (error) {
    console.error('获取盘点详情失败:', error)
  }
}

const handlePrint = (row) => {
  ElMessage.info('打印功能开发中')
}

onMounted(() => {
  fetchData()
})
</script>

<style lang="scss" scoped>
.inventory-check {
  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  
  .search-form {
    margin-bottom: 20px;
  }
}
</style>

<template>
  <div class="inventory-records">
    <el-card>
      <template #header>
        <span>库存记录</span>
      </template>
      
      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="关键词">
          <el-input
            v-model="searchForm.keyword"
            placeholder="药品名称/批次/单号"
            clearable
            @keyup.enter="handleSearch"
          />
        </el-form-item>
        <el-form-item label="记录类型">
          <el-select v-model="searchForm.record_type" placeholder="全部" clearable>
            <el-option label="入库" value="in" />
            <el-option label="出库" value="out" />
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
            :shortcuts="dateShortcuts"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">搜索</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
      
      <el-table :data="tableData" v-loading="loading" stripe>
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="drug_name" label="药品名称" min-width="150" />
        <el-table-column prop="record_type" label="类型" width="80">
          <template #default="{ row }">
            <el-tag :type="row.record_type === 'in' ? 'success' : 'danger'" size="small">
              {{ row.record_type === 'in' ? '入库' : '出库' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="reference_type" label="来源类型" width="100">
          <template #default="{ row }">
            <span>{{ getReferenceTypeLabel(row.reference_type) }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="reference_number" label="关联单号" width="150">
          <template #default="{ row }">
            <span v-if="row.reference_number">{{ row.reference_number }}</span>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column prop="batch_number" label="批次号" width="130" />
        <el-table-column prop="warehouse" label="仓库" width="100" />
        <el-table-column prop="before_quantity" label="变动前" width="100" align="right" />
        <el-table-column prop="change_quantity" label="变动数量" width="100" align="right">
          <template #default="{ row }">
            <span :class="{ 'text-success': row.record_type === 'in', 'text-danger': row.record_type === 'out' }">
              {{ row.record_type === 'in' ? '+' : '-' }}{{ row.change_quantity }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="after_quantity" label="变动后" width="100" align="right" />
        <el-table-column prop="total_cost" label="变动金额" width="120" align="right">
          <template #default="{ row }">
            <span v-if="row.total_cost">¥{{ row.total_cost.toFixed(2) }}</span>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column prop="operator_name" label="操作人" width="100" />
        <el-table-column prop="remark" label="备注" min-width="120">
          <template #default="{ row }">
            <span v-if="row.remark">{{ row.remark }}</span>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="操作时间" width="180">
          <template #default="{ row }">
            {{ formatDateTime(row.created_at) }}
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
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { getInventoryRecordsApi } from '@/api/inventory'
import dayjs from 'dayjs'

const loading = ref(false)

const searchForm = reactive({
  keyword: '',
  record_type: null,
  start_date: '',
  end_date: ''
})

const dateRange = ref([])

const pagination = reactive({
  currentPage: 1,
  pageSize: 20,
  total: 0
})

const tableData = ref([])

const dateShortcuts = [
  {
    text: '今天',
    value: () => {
      const end = new Date()
      const start = new Date()
      return [start, end]
    }
  },
  {
    text: '昨天',
    value: () => {
      const end = new Date()
      const start = new Date()
      start.setTime(start.getTime() - 3600 * 1000 * 24)
      end.setTime(end.getTime() - 3600 * 1000 * 24)
      return [start, end]
    }
  },
  {
    text: '最近7天',
    value: () => {
      const end = new Date()
      const start = new Date()
      start.setTime(start.getTime() - 3600 * 1000 * 24 * 7)
      return [start, end]
    }
  },
  {
    text: '最近30天',
    value: () => {
      const end = new Date()
      const start = new Date()
      start.setTime(start.getTime() - 3600 * 1000 * 24 * 30)
      return [start, end]
    }
  }
]

const getReferenceTypeLabel = (type) => {
  const labels = {
    'manual': '手工录入',
    'adjust': '库存调整',
    'settlement': '结算出库',
    'purchase': '采购入库'
  }
  return labels[type] || type || '-'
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
    
    if (searchForm.keyword) {
      params.keyword = searchForm.keyword
    }
    
    if (searchForm.record_type) {
      params.record_type = searchForm.record_type
    }
    
    if (dateRange.value && dateRange.value.length === 2) {
      params.start_date = dateRange.value[0]
      params.end_date = dateRange.value[1]
    }
    
    const res = await getInventoryRecordsApi(params)
    tableData.value = res.records || []
    pagination.total = res.total || 0
  } catch (error) {
    console.error('获取库存记录失败:', error)
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  pagination.currentPage = 1
  fetchData()
}

const handleReset = () => {
  searchForm.keyword = ''
  searchForm.record_type = null
  dateRange.value = []
  pagination.currentPage = 1
  fetchData()
}

onMounted(() => {
  fetchData()
})
</script>

<style lang="scss" scoped>
.inventory-records {
  .search-form {
    margin-bottom: 20px;
  }
}
</style>

<template>
  <div class="inventory-list">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>库存列表</span>
          <el-button type="primary" @click="handleAdd">
            <el-icon><Plus /></el-icon>
            新增入库
          </el-button>
        </div>
      </template>
      
      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="关键词">
          <el-input
            v-model="searchForm.keyword"
            placeholder="药品名称/编码/批次"
            clearable
            @keyup.enter="handleSearch"
          />
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="searchForm.status" placeholder="全部" clearable>
            <el-option label="库存预警" value="low_stock" />
            <el-option label="已过期" value="expired" />
            <el-option label="近效期" value="near_expired" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">搜索</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
      
      <el-table :data="tableData" v-loading="loading" stripe>
        <el-table-column prop="drug_code" label="药品编码" width="120" />
        <el-table-column prop="drug_name" label="药品名称" min-width="150" />
        <el-table-column prop="specification" label="规格" width="100" />
        <el-table-column prop="batch_number" label="批次号" width="130" />
        <el-table-column prop="production_date" label="生产日期" width="110" />
        <el-table-column prop="expiry_date" label="有效期" width="110">
          <template #default="{ row }">
            <span :class="{ 'text-danger': row.is_expired, 'text-warning': !row.is_expired && row.is_near_expired }">
              {{ row.expiry_date }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="warehouse" label="仓库" width="100" />
        <el-table-column prop="location" label="货位" width="80" />
        <el-table-column prop="quantity" label="库存数量" width="100">
          <template #default="{ row }">
            <span :class="{ 'text-danger': row.is_low_stock }">
              {{ row.quantity }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="min_stock" label="最低库存" width="80" />
        <el-table-column prop="unit_cost" label="单价成本" width="100">
          <template #default="{ row }">
            <span v-if="row.unit_cost">¥{{ row.unit_cost.toFixed(2) }}</span>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column prop="total_cost" label="库存总值" width="100">
          <template #default="{ row }">
            <span v-if="row.total_cost">¥{{ row.total_cost.toFixed(2) }}</span>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column prop="is_low_stock" label="状态" width="80">
          <template #default="{ row }">
            <el-tag v-if="row.is_expired" type="danger" size="small">已过期</el-tag>
            <el-tag v-else-if="row.is_low_stock" type="warning" size="small">库存预警</el-tag>
            <el-tag v-else-if="row.is_near_expired" type="warning" size="small">近效期</el-tag>
            <el-tag v-else type="success" size="small">正常</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="handleEdit(row)">编辑</el-button>
            <el-button type="success" link size="small" @click="handleAdjust(row, 'in')">入库</el-button>
            <el-button type="warning" link size="small" @click="handleAdjust(row, 'out')">出库</el-button>
            <el-button type="info" link size="small" @click="handleView(row)">详情</el-button>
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
    
    <el-dialog
      v-model="addDialogVisible"
      title="新增入库"
      width="600px"
      :close-on-click-modal="false"
    >
      <el-form
        ref="addFormRef"
        :model="addForm"
        :rules="addFormRules"
        label-width="100px"
      >
        <el-form-item label="选择药品" prop="drug_id">
          <el-select
            v-model="addForm.drug_id"
            placeholder="请选择药品"
            filterable
            style="width: 100%"
            @change="handleDrugChange"
          >
            <el-option
              v-for="drug in drugList"
              :key="drug.id"
              :label="`${drug.generic_name} (${drug.drug_code})`"
              :value="drug.id"
            />
          </el-select>
        </el-form-item>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="批次号" prop="batch_number">
              <el-input v-model="addForm.batch_number" placeholder="请输入批次号" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="入库数量" prop="quantity">
              <el-input-number
                v-model="addForm.quantity"
                :min="1"
                :max="99999"
                placeholder="请输入入库数量"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="生产日期">
              <el-date-picker
                v-model="addForm.production_date"
                type="date"
                placeholder="请选择生产日期"
                value-format="YYYY-MM-DD"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="有效期">
              <el-date-picker
                v-model="addForm.expiry_date"
                type="date"
                placeholder="请选择有效期"
                value-format="YYYY-MM-DD"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="仓库">
              <el-input v-model="addForm.warehouse" placeholder="请输入仓库" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="货位">
              <el-input v-model="addForm.location" placeholder="请输入货位" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="单价成本">
              <el-input-number
                v-model="addForm.unit_cost"
                :min="0"
                :precision="2"
                placeholder="请输入单价成本"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="最低库存">
              <el-input-number
                v-model="addForm.min_stock"
                :min="0"
                placeholder="请输入最低库存"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
        </el-row>
      </el-form>
      <template #footer>
        <el-button @click="addDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitLoading" @click="handleSubmitAdd">确定</el-button>
      </template>
    </el-dialog>
    
    <el-dialog
      v-model="editDialogVisible"
      title="编辑库存"
      width="500px"
      :close-on-click-modal="false"
    >
      <el-form
        ref="editFormRef"
        :model="editForm"
        label-width="100px"
      >
        <el-form-item label="药品编码">
          <el-input v-model="editForm.drug_code" disabled />
        </el-form-item>
        <el-form-item label="药品名称">
          <el-input v-model="editForm.drug_name" disabled />
        </el-form-item>
        <el-form-item label="批次号">
          <el-input v-model="editForm.batch_number" disabled />
        </el-form-item>
        <el-form-item label="当前库存">
          <el-input v-model="editForm.quantity" disabled />
        </el-form-item>
        <el-form-item label="仓库">
          <el-input v-model="editForm.warehouse" placeholder="请输入仓库" />
        </el-form-item>
        <el-form-item label="货位">
          <el-input v-model="editForm.location" placeholder="请输入货位" />
        </el-form-item>
        <el-form-item label="最低库存">
          <el-input-number
            v-model="editForm.min_stock"
            :min="0"
            placeholder="请输入最低库存"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="最高库存">
          <el-input-number
            v-model="editForm.max_stock"
            :min="0"
            placeholder="请输入最高库存"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="单价成本">
          <el-input-number
            v-model="editForm.unit_cost"
            :min="0"
            :precision="2"
            placeholder="请输入单价成本"
            style="width: 100%"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="editDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitLoading" @click="handleSubmitEdit">确定</el-button>
      </template>
    </el-dialog>
    
    <el-dialog
      v-model="adjustDialogVisible"
      :title="adjustType === 'in' ? '入库调整' : '出库调整'"
      width="400px"
      :close-on-click-modal="false"
    >
      <el-form
        ref="adjustFormRef"
        :model="adjustForm"
        :rules="adjustFormRules"
        label-width="100px"
      >
        <el-form-item label="药品名称">
          <el-input v-model="adjustForm.drug_name" disabled />
        </el-form-item>
        <el-form-item label="当前库存">
          <el-input v-model="adjustForm.quantity" disabled />
        </el-form-item>
        <el-form-item label="调整数量" prop="adjust_quantity">
          <el-input-number
            v-model="adjustForm.adjust_quantity"
            :min="1"
            :max="adjustType === 'out' ? adjustForm.quantity : 99999"
            placeholder="请输入调整数量"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="备注">
          <el-input
            v-model="adjustForm.remark"
            type="textarea"
            :rows="2"
            placeholder="请输入备注"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="adjustDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitLoading" @click="handleSubmitAdjust">确定</el-button>
      </template>
    </el-dialog>
    
    <el-dialog v-model="detailDialogVisible" title="库存详情" width="600px">
      <el-descriptions :column="2" border>
        <el-descriptions-item label="药品编码">{{ detailForm.drug_code }}</el-descriptions-item>
        <el-descriptions-item label="药品名称">{{ detailForm.drug_name }}</el-descriptions-item>
        <el-descriptions-item label="规格">{{ detailForm.specification }}</el-descriptions-item>
        <el-descriptions-item label="批次号">{{ detailForm.batch_number }}</el-descriptions-item>
        <el-descriptions-item label="生产日期">{{ detailForm.production_date || '-' }}</el-descriptions-item>
        <el-descriptions-item label="有效期">
          <span :class="{ 'text-danger': detailForm.is_expired }">
            {{ detailForm.expiry_date || '-' }}
          </span>
        </el-descriptions-item>
        <el-descriptions-item label="仓库">{{ detailForm.warehouse }}</el-descriptions-item>
        <el-descriptions-item label="货位">{{ detailForm.location || '-' }}</el-descriptions-item>
        <el-descriptions-item label="库存数量">
          <span :class="{ 'text-danger': detailForm.is_low_stock }">
            {{ detailForm.quantity }}
          </span>
        </el-descriptions-item>
        <el-descriptions-item label="最低库存">{{ detailForm.min_stock }}</el-descriptions-item>
        <el-descriptions-item label="单价成本">
          <span v-if="detailForm.unit_cost">¥{{ detailForm.unit_cost.toFixed(2) }}</span>
          <span v-else>-</span>
        </el-descriptions-item>
        <el-descriptions-item label="库存总值">
          <span v-if="detailForm.total_cost">¥{{ detailForm.total_cost.toFixed(2) }}</span>
          <span v-else>-</span>
        </el-descriptions-item>
        <el-descriptions-item label="状态" :span="2">
          <el-tag v-if="detailForm.is_expired" type="danger">已过期</el-tag>
          <el-tag v-else-if="detailForm.is_low_stock" type="warning">库存预警</el-tag>
          <el-tag v-else-if="detailForm.is_near_expired" type="warning">近效期</el-tag>
          <el-tag v-else type="success">正常</el-tag>
        </el-descriptions-item>
      </el-descriptions>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, watch } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getInventoryApi, getInventoryDetailApi, createInventoryApi, updateInventoryApi, adjustInventoryApi } from '@/api/inventory'
import { getDrugsApi } from '@/api/drugs'

const loading = ref(false)
const submitLoading = ref(false)
const drugList = ref([])

const addDialogVisible = ref(false)
const editDialogVisible = ref(false)
const adjustDialogVisible = ref(false)
const detailDialogVisible = ref(false)

const addFormRef = ref(null)
const editFormRef = ref(null)
const adjustFormRef = ref(null)

const adjustType = ref('in')

const searchForm = reactive({
  keyword: '',
  status: null
})

const pagination = reactive({
  currentPage: 1,
  pageSize: 20,
  total: 0
})

const tableData = ref([])

const addForm = reactive({
  drug_id: null,
  batch_number: '',
  quantity: 1,
  production_date: '',
  expiry_date: '',
  warehouse: '主仓库',
  location: '',
  unit_cost: null,
  min_stock: 0
})

const addFormRules = {
  drug_id: [
    { required: true, message: '请选择药品', trigger: 'change' }
  ],
  batch_number: [
    { required: true, message: '请输入批次号', trigger: 'blur' }
  ],
  quantity: [
    { required: true, message: '请输入入库数量', trigger: 'blur' }
  ]
}

const editForm = reactive({
  id: null,
  drug_code: '',
  drug_name: '',
  batch_number: '',
  quantity: 0,
  warehouse: '',
  location: '',
  min_stock: 0,
  max_stock: 0,
  unit_cost: null
})

const adjustForm = reactive({
  id: null,
  drug_name: '',
  quantity: 0,
  adjust_quantity: 1,
  remark: ''
})

const adjustFormRules = {
  adjust_quantity: [
    { required: true, message: '请输入调整数量', trigger: 'blur' }
  ]
}

const detailForm = reactive({
  drug_code: '',
  drug_name: '',
  specification: '',
  batch_number: '',
  production_date: '',
  expiry_date: '',
  warehouse: '',
  location: '',
  quantity: 0,
  min_stock: 0,
  unit_cost: null,
  total_cost: null,
  is_low_stock: false,
  is_expired: false,
  is_near_expired: false
})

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
    
    if (searchForm.status === 'low_stock') {
      params.is_low_stock = 'true'
    } else if (searchForm.status === 'expired') {
      params.is_expired = 'true'
    } else if (searchForm.status === 'near_expired') {
      params.is_near_expired = 'true'
    }
    
    const res = await getInventoryApi(params)
    tableData.value = res.inventory || []
    pagination.total = res.total || 0
  } catch (error) {
    console.error('获取库存列表失败:', error)
  } finally {
    loading.value = false
  }
}

const fetchDrugList = async () => {
  try {
    const res = await getDrugsApi({ page: 1, per_page: 1000 })
    drugList.value = res.drugs || []
  } catch (error) {
    console.error('获取药品列表失败:', error)
  }
}

const handleSearch = () => {
  pagination.currentPage = 1
  fetchData()
}

const handleReset = () => {
  searchForm.keyword = ''
  searchForm.status = null
  pagination.currentPage = 1
  fetchData()
}

const resetAddForm = () => {
  addForm.drug_id = null
  addForm.batch_number = ''
  addForm.quantity = 1
  addForm.production_date = ''
  addForm.expiry_date = ''
  addForm.warehouse = '主仓库'
  addForm.location = ''
  addForm.unit_cost = null
  addForm.min_stock = 0
}

const handleDrugChange = (drugId) => {
  const drug = drugList.value.find(d => d.id === drugId)
  if (drug) {
    addForm.unit_cost = drug.cost_price
  }
}

const handleAdd = () => {
  resetAddForm()
  addDialogVisible.value = true
}

const handleSubmitAdd = async () => {
  if (!addFormRef.value) return
  
  await addFormRef.value.validate(async (valid) => {
    if (valid) {
      submitLoading.value = true
      try {
        await createInventoryApi(addForm)
        ElMessage.success('入库成功')
        addDialogVisible.value = false
        fetchData()
      } catch (error) {
        console.error('入库失败:', error)
      } finally {
        submitLoading.value = false
      }
    }
  })
}

const handleEdit = (row) => {
  editForm.id = row.id
  editForm.drug_code = row.drug_code
  editForm.drug_name = row.drug_name
  editForm.batch_number = row.batch_number
  editForm.quantity = row.quantity
  editForm.warehouse = row.warehouse
  editForm.location = row.location || ''
  editForm.min_stock = row.min_stock
  editForm.max_stock = row.max_stock
  editForm.unit_cost = row.unit_cost
  
  editDialogVisible.value = true
}

const handleSubmitEdit = async () => {
  submitLoading.value = true
  try {
    const updateData = {
      warehouse: editForm.warehouse,
      location: editForm.location,
      min_stock: editForm.min_stock,
      max_stock: editForm.max_stock,
      unit_cost: editForm.unit_cost
    }
    await updateInventoryApi(editForm.id, updateData)
    ElMessage.success('更新成功')
    editDialogVisible.value = false
    fetchData()
  } catch (error) {
    console.error('更新失败:', error)
  } finally {
    submitLoading.value = false
  }
}

const handleAdjust = (row, type) => {
  adjustType.value = type
  adjustForm.id = row.id
  adjustForm.drug_name = row.drug_name
  adjustForm.quantity = row.quantity
  adjustForm.adjust_quantity = 1
  adjustForm.remark = ''
  
  adjustDialogVisible.value = true
}

const handleSubmitAdjust = async () => {
  if (!adjustFormRef.value) return
  
  await adjustFormRef.value.validate(async (valid) => {
    if (valid) {
      submitLoading.value = true
      try {
        const adjustQuantity = adjustType.value === 'in' ? adjustForm.adjust_quantity : -adjustForm.adjust_quantity
        
        await adjustInventoryApi(adjustForm.id, {
          adjust_quantity: adjustQuantity,
          remark: adjustForm.remark || (adjustType.value === 'in' ? '入库调整' : '出库调整')
        })
        
        ElMessage.success(adjustType.value === 'in' ? '入库成功' : '出库成功')
        adjustDialogVisible.value = false
        fetchData()
      } catch (error) {
        console.error('调整失败:', error)
      } finally {
        submitLoading.value = false
      }
    }
  })
}

const handleView = async (row) => {
  try {
    const res = await getInventoryDetailApi(row.id)
    Object.assign(detailForm, res)
    detailDialogVisible.value = true
  } catch (error) {
    console.error('获取详情失败:', error)
  }
}

onMounted(() => {
  fetchData()
  fetchDrugList()
})
</script>

<style lang="scss" scoped>
.inventory-list {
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

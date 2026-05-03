<template>
  <div class="drug-list">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>药品列表</span>
          <el-button type="primary" @click="handleAdd">
            <el-icon><Plus /></el-icon>
            新增药品
          </el-button>
        </div>
      </template>
      
      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="关键词">
          <el-input
            v-model="searchForm.keyword"
            placeholder="药品名称/编码"
            clearable
            @keyup.enter="handleSearch"
          />
        </el-form-item>
        <el-form-item label="药品分类">
          <el-select v-model="searchForm.category_id" placeholder="全部" clearable>
            <el-option
              v-for="cat in categoryList"
              :key="cat.id"
              :label="cat.name"
              :value="cat.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="医保药品">
          <el-select v-model="searchForm.is_medical_insurance" placeholder="全部" clearable>
            <el-option label="是" value="true" />
            <el-option label="否" value="false" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">搜索</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
      
      <el-table :data="tableData" v-loading="loading" stripe>
        <el-table-column prop="drug_code" label="药品编码" width="120" />
        <el-table-column prop="generic_name" label="药品名称" min-width="150" />
        <el-table-column prop="brand_name" label="商品名" width="120" />
        <el-table-column prop="specification" label="规格" width="120" />
        <el-table-column prop="dosage_form" label="剂型" width="100" />
        <el-table-column prop="manufacturer" label="生产厂家" min-width="150" />
        <el-table-column prop="category_name" label="分类" width="100" />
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
        <el-table-column prop="is_prescription" label="处方药" width="80">
          <template #default="{ row }">
            <el-tag :type="row.is_prescription ? 'warning' : 'info'" size="small">
              {{ row.is_prescription ? '是' : '否' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="is_active" label="状态" width="80">
          <template #default="{ row }">
            <el-tag :type="row.is_active ? 'success' : 'danger'" size="small">
              {{ row.is_active ? '启用' : '禁用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="180" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="handleEdit(row)">编辑</el-button>
            <el-button type="info" link size="small" @click="handleView(row)">详情</el-button>
            <el-button type="danger" link size="small" @click="handleDelete(row)">删除</el-button>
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
      v-model="dialogVisible"
      :title="isEdit ? '编辑药品' : '新增药品'"
      width="700px"
      :close-on-click-modal="false"
    >
      <el-form
        ref="formRef"
        :model="formData"
        :rules="formRules"
        label-width="100px"
      >
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="药品编码" prop="drug_code">
              <el-input v-model="formData.drug_code" placeholder="请输入药品编码" :disabled="isEdit" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="药品名称" prop="generic_name">
              <el-input v-model="formData.generic_name" placeholder="请输入药品名称" />
            </el-form-item>
          </el-col>
        </el-row>
        
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="商品名">
              <el-input v-model="formData.brand_name" placeholder="请输入商品名" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="规格">
              <el-input v-model="formData.specification" placeholder="请输入规格" />
            </el-form-item>
          </el-col>
        </el-row>
        
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="剂型">
              <el-select v-model="formData.dosage_form" placeholder="请选择剂型" style="width: 100%">
                <el-option label="片剂" value="片剂" />
                <el-option label="胶囊剂" value="胶囊剂" />
                <el-option label="注射剂" value="注射剂" />
                <el-option label="颗粒剂" value="颗粒剂" />
                <el-option label="口服液" value="口服液" />
                <el-option label="软膏剂" value="软膏剂" />
                <el-option label="其他" value="其他" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="单位">
              <el-input v-model="formData.unit" placeholder="请输入单位" />
            </el-form-item>
          </el-col>
        </el-row>
        
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="生产厂家">
              <el-input v-model="formData.manufacturer" placeholder="请输入生产厂家" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="批准文号">
              <el-input v-model="formData.approval_number" placeholder="请输入批准文号" />
            </el-form-item>
          </el-col>
        </el-row>
        
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="药品分类" prop="category_id">
              <el-select v-model="formData.category_id" placeholder="请选择分类" style="width: 100%">
                <el-option
                  v-for="cat in categoryList"
                  :key="cat.id"
                  :label="cat.name"
                  :value="cat.id"
                />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="单价" prop="unit_price">
              <el-input-number
                v-model="formData.unit_price"
                :precision="2"
                :min="0"
                placeholder="请输入单价"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
        </el-row>
        
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="成本价">
              <el-input-number
                v-model="formData.cost_price"
                :precision="2"
                :min="0"
                placeholder="请输入成本价"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="零售价">
              <el-input-number
                v-model="formData.retail_price"
                :precision="2"
                :min="0"
                placeholder="请输入零售价"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
        </el-row>
        
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="医保药品">
              <el-switch
                v-model="formData.is_medical_insurance"
                active-text="是"
                inactive-text="否"
              />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="处方药">
              <el-switch
                v-model="formData.is_prescription"
                active-text="是"
                inactive-text="否"
              />
            </el-form-item>
          </el-col>
        </el-row>
        
        <el-row :gutter="20" v-if="formData.is_medical_insurance">
          <el-col :span="12">
            <el-form-item label="医保编码">
              <el-input v-model="formData.medical_insurance_code" placeholder="请输入医保编码" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="医保类型">
              <el-select v-model="formData.medical_insurance_type" placeholder="请选择医保类型" style="width: 100%">
                <el-option label="甲类" value="甲类" />
                <el-option label="乙类" value="乙类" />
                <el-option label="丙类" value="丙类" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        
        <el-row :gutter="20" v-if="formData.is_medical_insurance">
          <el-col :span="12">
            <el-form-item label="报销比例">
              <el-slider
                v-model="formData.medical_insurance_ratio"
                :min="0"
                :max="1"
                :step="0.1"
                :format-tooltip="val => `${val * 100}%`"
              />
            </el-form-item>
          </el-col>
        </el-row>
        
        <el-form-item label="药品描述">
          <el-input
            v-model="formData.description"
            type="textarea"
            :rows="3"
            placeholder="请输入药品描述"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitLoading" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>
    
    <el-dialog v-model="detailVisible" title="药品详情" width="600px">
      <el-descriptions :column="2" border>
        <el-descriptions-item label="药品编码">{{ formData.drug_code }}</el-descriptions-item>
        <el-descriptions-item label="药品名称">{{ formData.generic_name }}</el-descriptions-item>
        <el-descriptions-item label="商品名">{{ formData.brand_name || '-' }}</el-descriptions-item>
        <el-descriptions-item label="规格">{{ formData.specification || '-' }}</el-descriptions-item>
        <el-descriptions-item label="剂型">{{ formData.dosage_form || '-' }}</el-descriptions-item>
        <el-descriptions-item label="单位">{{ formData.unit || '-' }}</el-descriptions-item>
        <el-descriptions-item label="生产厂家">{{ formData.manufacturer || '-' }}</el-descriptions-item>
        <el-descriptions-item label="批准文号">{{ formData.approval_number || '-' }}</el-descriptions-item>
        <el-descriptions-item label="单价">
          <span class="text-primary">¥{{ formData.unit_price?.toFixed(2) }}</span>
        </el-descriptions-item>
        <el-descriptions-item label="成本价">
          <span>¥{{ formData.cost_price?.toFixed(2) || '-' }}</span>
        </el-descriptions-item>
        <el-descriptions-item label="医保药品">
          <el-tag :type="formData.is_medical_insurance ? 'success' : 'info'" size="small">
            {{ formData.is_medical_insurance ? '是' : '否' }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="处方药">
          <el-tag :type="formData.is_prescription ? 'warning' : 'info'" size="small">
            {{ formData.is_prescription ? '是' : '否' }}
          </el-tag>
        </el-descriptions-item>
      </el-descriptions>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getDrugsApi, getDrugApi, createDrugApi, updateDrugApi, deleteDrugApi, getDrugCategoriesApi } from '@/api/drugs'

const loading = ref(false)
const submitLoading = ref(false)
const dialogVisible = ref(false)
const detailVisible = ref(false)
const isEdit = ref(false)
const formRef = ref(null)

const searchForm = reactive({
  keyword: '',
  category_id: null,
  is_medical_insurance: null
})

const pagination = reactive({
  currentPage: 1,
  pageSize: 20,
  total: 0
})

const tableData = ref([])
const categoryList = ref([])

const formData = reactive({
  drug_code: '',
  generic_name: '',
  brand_name: '',
  specification: '',
  dosage_form: '',
  manufacturer: '',
  approval_number: '',
  category_id: null,
  unit: '盒',
  packing_spec: '',
  storage_condition: '',
  valid_days: null,
  is_medical_insurance: false,
  medical_insurance_code: '',
  medical_insurance_type: '',
  medical_insurance_ratio: 0.7,
  unit_price: null,
  cost_price: null,
  retail_price: null,
  member_price: null,
  is_prescription: false,
  description: '',
  is_active: true
})

const formRules = {
  drug_code: [
    { required: true, message: '请输入药品编码', trigger: 'blur' }
  ],
  generic_name: [
    { required: true, message: '请输入药品名称', trigger: 'blur' }
  ],
  category_id: [
    { required: true, message: '请选择药品分类', trigger: 'change' }
  ],
  unit_price: [
    { required: true, message: '请输入单价', trigger: 'blur' }
  ]
}

const fetchCategories = async () => {
  try {
    const res = await getDrugCategoriesApi()
    categoryList.value = res
  } catch (error) {
    console.error('获取分类列表失败:', error)
  }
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
    if (searchForm.category_id) {
      params.category_id = searchForm.category_id
    }
    if (searchForm.is_medical_insurance !== null) {
      params.is_medical_insurance = searchForm.is_medical_insurance
    }
    
    const res = await getDrugsApi(params)
    tableData.value = res.drugs || []
    pagination.total = res.total || 0
  } catch (error) {
    console.error('获取药品列表失败:', error)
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
  searchForm.category_id = null
  searchForm.is_medical_insurance = null
  pagination.currentPage = 1
  fetchData()
}

const resetForm = () => {
  formData.drug_code = ''
  formData.generic_name = ''
  formData.brand_name = ''
  formData.specification = ''
  formData.dosage_form = ''
  formData.manufacturer = ''
  formData.approval_number = ''
  formData.category_id = null
  formData.unit = '盒'
  formData.is_medical_insurance = false
  formData.medical_insurance_code = ''
  formData.medical_insurance_type = ''
  formData.medical_insurance_ratio = 0.7
  formData.unit_price = null
  formData.cost_price = null
  formData.retail_price = null
  formData.is_prescription = false
  formData.description = ''
}

const handleAdd = () => {
  resetForm()
  isEdit.value = false
  dialogVisible.value = true
}

const handleEdit = async (row) => {
  resetForm()
  isEdit.value = true
  
  try {
    const res = await getDrugApi(row.id)
    Object.assign(formData, res)
  } catch (error) {
    console.error('获取药品详情失败:', error)
  }
  
  dialogVisible.value = true
}

const handleView = async (row) => {
  resetForm()
  
  try {
    const res = await getDrugApi(row.id)
    Object.assign(formData, res)
  } catch (error) {
    console.error('获取药品详情失败:', error)
  }
  
  detailVisible.value = true
}

const handleDelete = (row) => {
  ElMessageBox.confirm(`确定要删除药品"${row.generic_name}"吗？`, '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await deleteDrugApi(row.id)
      ElMessage.success('删除成功')
      fetchData()
    } catch (error) {
      console.error('删除药品失败:', error)
    }
  }).catch(() => {})
}

const handleSubmit = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (valid) {
      submitLoading.value = true
      try {
        if (isEdit.value) {
          await updateDrugApi(formData.id || tableData.value.find(d => d.drug_code === formData.drug_code)?.id, formData)
          ElMessage.success('更新成功')
        } else {
          await createDrugApi(formData)
          ElMessage.success('创建成功')
        }
        
        dialogVisible.value = false
        fetchData()
      } catch (error) {
        console.error('提交失败:', error)
      } finally {
        submitLoading.value = false
      }
    }
  })
}

onMounted(() => {
  fetchCategories()
  fetchData()
})
</script>

<style lang="scss" scoped>
.drug-list {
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

import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/store/user'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/login/index.vue'),
    meta: { title: '登录', requiresAuth: false }
  },
  {
    path: '/',
    component: () => import('@/layouts/MainLayout.vue'),
    redirect: '/dashboard',
    meta: { requiresAuth: true },
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/dashboard/index.vue'),
        meta: { title: '首页', icon: 'HomeFilled' }
      },
      {
        path: 'drugs',
        name: 'Drugs',
        meta: { title: '药品管理', icon: 'MedicineBox' },
        children: [
          {
            path: 'list',
            name: 'DrugList',
            component: () => import('@/views/drugs/list.vue'),
            meta: { title: '药品列表', icon: 'List' }
          },
          {
            path: 'categories',
            name: 'DrugCategories',
            component: () => import('@/views/drugs/categories.vue'),
            meta: { title: '药品分类', icon: 'Folder' }
          }
        ]
      },
      {
        path: 'prescriptions',
        name: 'Prescriptions',
        meta: { title: '处方管理', icon: 'Document' },
        children: [
          {
            path: 'create',
            name: 'CreatePrescription',
            component: () => import('@/views/prescriptions/create.vue'),
            meta: { title: '新建处方', icon: 'Edit' }
          },
          {
            path: 'list',
            name: 'PrescriptionList',
            component: () => import('@/views/prescriptions/list.vue'),
            meta: { title: '处方列表', icon: 'List' }
          },
          {
            path: 'review',
            name: 'ReviewPrescription',
            component: () => import('@/views/prescriptions/review.vue'),
            meta: { title: '处方审核', icon: 'Checked' }
          }
        ]
      },
      {
        path: 'insurance',
        name: 'Insurance',
        meta: { title: '医保管理', icon: 'CreditCard' },
        children: [
          {
            path: 'verify',
            name: 'VerifyCard',
            component: () => import('@/views/insurance/verify.vue'),
            meta: { title: '医保核验', icon: 'View' }
          },
          {
            path: 'settlement',
            name: 'Settlement',
            component: () => import('@/views/insurance/settlement.vue'),
            meta: { title: '医保结算', icon: 'Money' }
          },
          {
            path: 'history',
            name: 'SettlementHistory',
            component: () => import('@/views/insurance/history.vue'),
            meta: { title: '结算记录', icon: 'Tickets' }
          },
          {
            path: 'cards',
            name: 'InsuranceCards',
            component: () => import('@/views/insurance/cards.vue'),
            meta: { title: '医保卡管理', icon: 'Postcard' }
          }
        ]
      },
      {
        path: 'inventory',
        name: 'Inventory',
        meta: { title: '库存管理', icon: 'Box' },
        children: [
          {
            path: 'list',
            name: 'InventoryList',
            component: () => import('@/views/inventory/list.vue'),
            meta: { title: '库存列表', icon: 'List' }
          },
          {
            path: 'records',
            name: 'InventoryRecords',
            component: () => import('@/views/inventory/records.vue'),
            meta: { title: '库存记录', icon: 'DocumentCopy' }
          },
          {
            path: 'check',
            name: 'InventoryCheck',
            component: () => import('@/views/inventory/check.vue'),
            meta: { title: '库存盘点', icon: 'Search' }
          }
        ]
      },
      {
        path: 'reports',
        name: 'Reports',
        meta: { title: '报表管理', icon: 'DataLine' },
        children: [
          {
            path: 'daily',
            name: 'DailyReport',
            component: () => import('@/views/reports/daily.vue'),
            meta: { title: '日报表', icon: 'Calendar' }
          },
          {
            path: 'sales',
            name: 'SalesReport',
            component: () => import('@/views/reports/sales.vue'),
            meta: { title: '销售报表', icon: 'TrendCharts' }
          },
          {
            path: 'inventory',
            name: 'InventoryReport',
            component: () => import('@/views/reports/inventory.vue'),
            meta: { title: '库存报表', icon: 'PieChart' }
          }
        ]
      },
      {
        path: 'accounting',
        name: 'Accounting',
        meta: { title: '账务核对', icon: 'Coin' },
        children: [
          {
            path: 'reconciliation',
            name: 'Reconciliation',
            component: () => import('@/views/accounting/reconciliation.vue'),
            meta: { title: '医保对账', icon: 'BalanceScale' }
          },
          {
            path: 'adjustments',
            name: 'Adjustments',
            component: () => import('@/views/accounting/adjustments.vue'),
            meta: { title: '账务调整', icon: 'EditPen' }
          }
        ]
      },
      {
        path: 'system',
        name: 'System',
        meta: { title: '系统管理', icon: 'Setting' },
        children: [
          {
            path: 'users',
            name: 'UserManagement',
            component: () => import('@/views/system/users.vue'),
            meta: { title: '用户管理', icon: 'User' }
          },
          {
            path: 'roles',
            name: 'RoleManagement',
            component: () => import('@/views/system/roles.vue'),
            meta: { title: '角色权限', icon: 'UserFilled' }
          },
          {
            path: 'profile',
            name: 'Profile',
            component: () => import('@/views/system/profile.vue'),
            meta: { title: '个人中心', icon: 'User' }
          }
        ]
      }
    ]
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    component: () => import('@/views/error/404.vue'),
    meta: { title: '页面不存在' }
  }
]

const router = createRouter({
  history: createWebHistory(process.env.BASE_URL),
  routes
})

router.beforeEach((to, from, next) => {
  document.title = to.meta.title ? `${to.meta.title} - 零售药店医保综合管理平台` : '零售药店医保综合管理平台'
  
  const userStore = useUserStore()
  const isLoggedIn = userStore.isLoggedIn
  
  if (to.meta.requiresAuth !== false && !isLoggedIn) {
    next({ name: 'Login', query: { redirect: to.fullPath } })
  } else {
    next()
  }
})

export default router

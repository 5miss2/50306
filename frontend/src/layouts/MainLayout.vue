<template>
  <el-container class="main-layout">
    <el-aside width="220px" class="sidebar">
      <div class="logo">
        <el-icon size="32" color="#409eff"><MedicineBox /></el-icon>
        <span class="logo-text">医保管理系统</span>
      </div>
      <el-menu
        :default-active="activeMenu"
        :collapse="isCollapse"
        :collapse-transition="false"
        router
        background-color="#304156"
        text-color="#bfcbd9"
        active-text-color="#409eff"
      >
        <el-menu-item index="/dashboard">
          <el-icon><HomeFilled /></el-icon>
          <template #title>首页</template>
        </el-menu-item>
        
        <el-sub-menu index="drugs">
          <template #title>
            <el-icon><MedicineBox /></el-icon>
            <span>药品管理</span>
          </template>
          <el-menu-item index="/drugs/list">药品列表</el-menu-item>
          <el-menu-item index="/drugs/categories">药品分类</el-menu-item>
        </el-sub-menu>
        
        <el-sub-menu index="prescriptions">
          <template #title>
            <el-icon><Document /></el-icon>
            <span>处方管理</span>
          </template>
          <el-menu-item index="/prescriptions/create">新建处方</el-menu-item>
          <el-menu-item index="/prescriptions/list">处方列表</el-menu-item>
          <el-menu-item index="/prescriptions/review">处方审核</el-menu-item>
        </el-sub-menu>
        
        <el-sub-menu index="insurance">
          <template #title>
            <el-icon><CreditCard /></el-icon>
            <span>医保管理</span>
          </template>
          <el-menu-item index="/insurance/verify">医保核验</el-menu-item>
          <el-menu-item index="/insurance/settlement">医保结算</el-menu-item>
          <el-menu-item index="/insurance/history">结算记录</el-menu-item>
          <el-menu-item index="/insurance/cards">医保卡管理</el-menu-item>
        </el-sub-menu>
        
        <el-sub-menu index="inventory">
          <template #title>
            <el-icon><Box /></el-icon>
            <span>库存管理</span>
          </template>
          <el-menu-item index="/inventory/list">库存列表</el-menu-item>
          <el-menu-item index="/inventory/records">库存记录</el-menu-item>
          <el-menu-item index="/inventory/check">库存盘点</el-menu-item>
        </el-sub-menu>
        
        <el-sub-menu index="reports">
          <template #title>
            <el-icon><DataLine /></el-icon>
            <span>报表管理</span>
          </template>
          <el-menu-item index="/reports/daily">日报表</el-menu-item>
          <el-menu-item index="/reports/sales">销售报表</el-menu-item>
          <el-menu-item index="/reports/inventory">库存报表</el-menu-item>
        </el-sub-menu>
        
        <el-sub-menu index="accounting">
          <template #title>
            <el-icon><Coin /></el-icon>
            <span>账务核对</span>
          </template>
          <el-menu-item index="/accounting/reconciliation">医保对账</el-menu-item>
          <el-menu-item index="/accounting/adjustments">账务调整</el-menu-item>
        </el-sub-menu>
        
        <el-sub-menu index="system">
          <template #title>
            <el-icon><Setting /></el-icon>
            <span>系统管理</span>
          </template>
          <el-menu-item index="/system/users">用户管理</el-menu-item>
          <el-menu-item index="/system/roles">角色权限</el-menu-item>
          <el-menu-item index="/system/profile">个人中心</el-menu-item>
        </el-sub-menu>
      </el-menu>
    </el-aside>
    
    <el-container>
      <el-header class="header">
        <div class="header-left">
          <el-icon class="collapse-icon" @click="toggleCollapse">
            <Fold v-if="!isCollapse" />
            <Expand v-else />
          </el-icon>
          <el-breadcrumb separator="/">
            <el-breadcrumb-item :to="{ path: '/dashboard' }">首页</el-breadcrumb-item>
            <el-breadcrumb-item v-for="item in breadcrumbs" :key="item.path">
              {{ item.title }}
            </el-breadcrumb-item>
          </el-breadcrumb>
        </div>
        <div class="header-right">
          <el-dropdown @command="handleCommand">
            <span class="user-info">
              <el-icon><UserFilled /></el-icon>
              <span class="username">{{ userStore.userInfo.real_name || userStore.userInfo.username }}</span>
              <el-icon><ArrowDown /></el-icon>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">
                  <el-icon><User /></el-icon>
                  个人中心
                </el-dropdown-item>
                <el-dropdown-item command="logout" divided>
                  <el-icon><SwitchButton /></el-icon>
                  退出登录
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>
      
      <el-main class="main-content">
        <router-view v-slot="{ Component }">
          <transition name="fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '@/store/user'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const isCollapse = ref(false)

const activeMenu = computed(() => {
  return route.path
})

const breadcrumbs = computed(() => {
  const matched = route.matched.filter(item => item.meta && item.meta.title)
  return matched.slice(1).map(item => ({
    path: item.path,
    title: item.meta.title
  }))
})

const toggleCollapse = () => {
  isCollapse.value = !isCollapse.value
}

const handleCommand = (command) => {
  if (command === 'logout') {
    userStore.logout()
  } else if (command === 'profile') {
    router.push('/system/profile')
  }
}
</script>

<style lang="scss" scoped>
.main-layout {
  width: 100%;
  height: 100%;
}

.sidebar {
  background-color: #304156;
  overflow: hidden;
  
  .logo {
    display: flex;
    align-items: center;
    justify-content: center;
    height: 60px;
    padding: 0 16px;
    background-color: #2b3a4a;
    
    .logo-text {
      margin-left: 10px;
      color: #fff;
      font-size: 16px;
      font-weight: bold;
      white-space: nowrap;
    }
  }
  
  :deep(.el-menu) {
    border-right: none;
    
    .el-sub-menu__title,
    .el-menu-item {
      height: 50px;
      line-height: 50px;
    }
  }
}

.header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  background-color: #fff;
  box-shadow: 0 1px 4px rgba(0, 21, 41, 0.08);
  padding: 0 20px;
  
  .header-left {
    display: flex;
    align-items: center;
    
    .collapse-icon {
      font-size: 20px;
      cursor: pointer;
      margin-right: 20px;
    }
  }
  
  .header-right {
    .user-info {
      display: flex;
      align-items: center;
      cursor: pointer;
      padding: 0 10px;
      height: 60px;
      
      .username {
        margin: 0 8px;
      }
    }
  }
}

.main-content {
  background-color: #f0f2f5;
  padding: 20px;
  overflow-y: auto;
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>

<template>
  <header class="site-header">
    <div class="container header-content">
      <div class="header-left">
        <router-link to="/" class="logo">
          <span class="logo-text">QASite</span>
        </router-link>
        <nav class="nav-links" :class="{ open: mobileMenuOpen }">
          <router-link to="/" class="nav-link" @click="closeMobileMenu">首页</router-link>
          <router-link to="/tags" class="nav-link" @click="closeMobileMenu">标签</router-link>
        </nav>
      </div>
      <div class="header-right">
        <template v-if="authStore.isAuthenticated && authStore.user">
          <span class="user-info">
            <el-icon><User /></el-icon>
            <span class="username">{{ authStore.user.username }}</span>
            <el-badge :value="authStore.user.reputation" type="warning" class="reputation-badge">
              <el-icon><Star /></el-icon>
            </el-badge>
          </span>
          <router-link to="/ask" class="nav-link" @click="closeMobileMenu">
            <el-button type="primary" size="small">提问</el-button>
          </router-link>
          <router-link
            :to="`/users/${authStore.user.id}`"
            class="nav-link"
            @click="closeMobileMenu"
          >
            个人主页
          </router-link>
          <el-button type="text" @click="handleLogout" class="logout-btn">退出</el-button>
        </template>
        <template v-else>
          <router-link to="/login" class="nav-link" @click="closeMobileMenu">
            <el-button size="small">登录</el-button>
          </router-link>
          <router-link to="/register" class="nav-link" @click="closeMobileMenu">
            <el-button type="primary" size="small">注册</el-button>
          </router-link>
        </template>
      </div>
      <el-button
        class="mobile-menu-btn"
        :icon="mobileMenuOpen ? Close : Menu"
        circle
        @click="toggleMobileMenu"
      />
    </div>
  </header>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { User, Star, Menu, Close } from '@element-plus/icons-vue'
import { useAuthStore } from '@/stores/auth'
import { ElMessage } from 'element-plus'

const authStore = useAuthStore()
const router = useRouter()
const mobileMenuOpen = ref(false)

function toggleMobileMenu() {
  mobileMenuOpen.value = !mobileMenuOpen.value
}

function closeMobileMenu() {
  mobileMenuOpen.value = false
}

async function handleLogout() {
  try {
    await authStore.logout()
    ElMessage.success('已退出登录')
    router.push('/')
  } catch {
    ElMessage.error('退出失败')
  }
  closeMobileMenu()
}
</script>

<style scoped>
.site-header {
  background-color: #fff;
  border-bottom: 1px solid #e4e7ed;
  position: sticky;
  top: 0;
  z-index: 100;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.08);
}

.header-content {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 60px;
  gap: 24px;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 32px;
}

.logo {
  text-decoration: none;
  display: flex;
  align-items: center;
}

.logo-text {
  font-size: 24px;
  font-weight: 700;
  color: #409eff;
  letter-spacing: -0.5px;
}

.nav-links {
  display: flex;
  align-items: center;
  gap: 8px;
}

.nav-link {
  text-decoration: none;
  color: #606266;
  font-size: 14px;
  padding: 4px 8px;
  border-radius: 4px;
  transition: all 0.2s;
}

.nav-link:hover {
  color: #409eff;
  background-color: #ecf5ff;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 12px;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 8px;
  color: #606266;
  font-size: 14px;
}

.username {
  font-weight: 500;
}

.reputation-badge {
  margin-left: 4px;
}

.logout-btn {
  color: #909399;
}

.logout-btn:hover {
  color: #f56c6c;
}

.mobile-menu-btn {
  display: none;
}

@media (max-width: 768px) {
  .mobile-menu-btn {
    display: flex;
  }

  .header-left {
    flex: 1;
  }

  .nav-links {
    display: none;
    position: absolute;
    top: 60px;
    left: 0;
    right: 0;
    background: #fff;
    flex-direction: column;
    padding: 16px;
    border-bottom: 1px solid #e4e7ed;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  }

  .nav-links.open {
    display: flex;
  }

  .header-right {
    display: none;
  }

  .header-right.open {
    display: flex;
  }

  .header-content {
    flex-wrap: wrap;
  }
}
</style>

<template>
  <footer class="site-footer">
    <div class="container footer-content">
      <span class="copyright">&copy; {{ currentYear }} QASite. All rights reserved.</span>
    </div>
  </footer>
</template>

<script setup lang="ts">
const currentYear = new Date().getFullYear()
</script>

<style scoped>
.site-footer {
  background-color: #fff;
  border-top: 1px solid #e4e7ed;
  padding: 20px 0;
  margin-top: auto;
}

.footer-content {
  text-align: center;
  color: #909399;
  font-size: 14px;
}
</style>

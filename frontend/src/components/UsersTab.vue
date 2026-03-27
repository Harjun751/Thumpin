<template>
  <div class="users-tab">
    <div class="coming-soon-content">
      <svg width="48" height="48" viewBox="0 0 24 24" fill="none">
        <circle cx="12" cy="8" r="4" stroke="#c084fc" stroke-width="1.5"/>
        <path d="M4 20c0-4 3.6-7 8-7s8 3 8 7" stroke="#c084fc" stroke-width="1.5" stroke-linecap="round"/>
      </svg>
      <p class="coming-soon-text">Coming Soon</p>
      <p class="coming-soon-hint">User list will appear here</p>
    </div>
  </div>
</template>

<style scoped>
.users-tab {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 400px;
}

.coming-soon-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
}

.coming-soon-text {
  font-family: 'Sarpanch', sans-serif;
  font-weight: 900;
  font-size: 24px;
  color: #c084fc;
}

.coming-soon-hint {
  font-family: 'Inter', sans-serif;
  font-weight: 400;
  font-size: 14px;
  color: #7c5caa;
}
</style>

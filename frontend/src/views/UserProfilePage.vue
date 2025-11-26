<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { userService, connectionService } from '../services/api'
import { useAuthStore } from '../stores/auth'

const route = useRoute()
const authStore = useAuthStore()

const user = ref(null)
const loading = ref(true)
const connectionStatus = ref(null)

onMounted(async () => {
  try {
    const userId = route.params.id
    const response = await userService.getUser(userId)
    user.value = response.data
    
    // Check connection status
    const connectionsRes = await connectionService.getConnections()
    const connection = connectionsRes.data.find(c => 
      (c.from_user.id == userId || c.to_user.id == userId)
    )
    connectionStatus.value = connection?.status || null
  } catch (error) {
    console.error('Error loading user:', error)
  } finally {
    loading.value = false
  }
})

const sendConnectionRequest = async () => {
  try {
    await connectionService.createConnection(user.value.id)
    connectionStatus.value = 'pending'
  } catch (error) {
    console.error('Error sending connection request:', error)
  }
}
</script>

<template>
  <div class="user-profile-page">
    <div v-if="loading" class="loading">
      <div class="spinner"></div>
    </div>
    
    <template v-else-if="user">
      <div class="profile-header card">
        <div class="profile-avatar">
          <div class="avatar avatar-lg">{{ user.first_name?.[0] || user.username?.[0] || '?' }}</div>
        </div>
        <div class="profile-info">
          <h1>{{ user.first_name }} {{ user.last_name }}</h1>
          <p class="text-muted" v-if="user.current_position">{{ user.current_position }}</p>
          <p class="text-muted" v-if="user.current_company">at {{ user.current_company }}</p>
          <div class="profile-badges">
            <span class="badge" v-if="user.graduation_year">Class of {{ user.graduation_year }}</span>
            <span class="badge" v-if="user.major">{{ user.major }}</span>
          </div>
        </div>
        <div class="profile-actions" v-if="user.id !== authStore.user?.id">
          <button 
            v-if="!connectionStatus"
            @click="sendConnectionRequest" 
            class="btn btn-primary"
          >
            Connect
          </button>
          <span v-else-if="connectionStatus === 'pending'" class="badge">Request Pending</span>
          <span v-else-if="connectionStatus === 'accepted'" class="badge badge-success">Connected</span>
        </div>
      </div>
      
      <div class="profile-details card">
        <h2>About</h2>
        <p v-if="user.bio">{{ user.bio }}</p>
        <p v-else class="text-muted">No bio available.</p>
        
        <h3 v-if="user.location || user.linkedin_url">Contact & Links</h3>
        <div class="info-grid">
          <div class="info-item" v-if="user.location">
            <strong>Location</strong>
            <span>{{ user.location }}</span>
          </div>
          <div class="info-item" v-if="user.linkedin_url">
            <strong>LinkedIn</strong>
            <a :href="user.linkedin_url" target="_blank">View Profile</a>
          </div>
        </div>
      </div>
    </template>
    
    <div v-else class="card text-center">
      <p>User not found</p>
    </div>
  </div>
</template>

<style scoped>
.user-profile-page {
  max-width: 800px;
  margin: 0 auto;
}

.profile-header {
  display: flex;
  align-items: center;
  gap: 1.5rem;
  margin-bottom: 1.5rem;
}

.profile-avatar .avatar {
  width: 100px;
  height: 100px;
  font-size: 2.5rem;
}

.profile-info {
  flex: 1;
}

.profile-info h1 {
  margin: 0 0 0.25rem 0;
}

.profile-badges {
  display: flex;
  gap: 0.5rem;
  margin-top: 0.75rem;
}

.profile-details h2 {
  margin-top: 0;
}

.profile-details h3 {
  margin-top: 1.5rem;
}

.info-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1rem;
}

.info-item {
  display: flex;
  flex-direction: column;
}

.info-item strong {
  font-size: 0.875rem;
  color: var(--text-light);
  margin-bottom: 0.25rem;
}

@media (max-width: 600px) {
  .profile-header {
    flex-direction: column;
    text-align: center;
  }
}
</style>

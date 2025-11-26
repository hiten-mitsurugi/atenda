<script setup>
import { ref, onMounted, computed } from 'vue'
import { connectionService } from '../services/api'
import { useAuthStore } from '../stores/auth'

const authStore = useAuthStore()
const currentUser = computed(() => authStore.user)

const connections = ref([])
const pendingReceived = ref([])
const pendingSent = ref([])
const loading = ref(true)
const activeTab = ref('connections')

onMounted(async () => {
  await fetchConnections()
})

const fetchConnections = async () => {
  loading.value = true
  try {
    const [connectionsRes, pendingRes] = await Promise.all([
      connectionService.getConnections(),
      connectionService.getPendingConnections()
    ])
    
    const allConnections = connectionsRes.data
    connections.value = allConnections.filter(c => c.status === 'accepted')
    pendingSent.value = allConnections.filter(c => 
      c.status === 'pending' && c.from_user?.id === currentUser.value?.id
    )
    pendingReceived.value = pendingRes.data
  } catch (error) {
    console.error('Error fetching connections:', error)
  } finally {
    loading.value = false
  }
}

const acceptConnection = async (connectionId) => {
  try {
    await connectionService.acceptConnection(connectionId)
    await fetchConnections()
  } catch (error) {
    console.error('Error accepting connection:', error)
  }
}

const rejectConnection = async (connectionId) => {
  try {
    await connectionService.rejectConnection(connectionId)
    await fetchConnections()
  } catch (error) {
    console.error('Error rejecting connection:', error)
  }
}

const removeConnection = async (connectionId) => {
  if (!confirm('Are you sure you want to remove this connection?')) return
  
  try {
    await connectionService.deleteConnection(connectionId)
    await fetchConnections()
  } catch (error) {
    console.error('Error removing connection:', error)
  }
}

const getOtherUser = (connection) => {
  if (connection.from_user?.id === currentUser.value?.id) {
    return connection.to_user
  }
  return connection.from_user
}
</script>

<template>
  <div class="connections-page">
    <h1>Connections</h1>
    
    <div class="tabs">
      <button 
        :class="['tab', { active: activeTab === 'connections' }]"
        @click="activeTab = 'connections'"
      >
        Connections ({{ connections.length }})
      </button>
      <button 
        :class="['tab', { active: activeTab === 'received' }]"
        @click="activeTab = 'received'"
      >
        Requests ({{ pendingReceived.length }})
      </button>
      <button 
        :class="['tab', { active: activeTab === 'sent' }]"
        @click="activeTab = 'sent'"
      >
        Sent ({{ pendingSent.length }})
      </button>
    </div>
    
    <div v-if="loading" class="loading">
      <div class="spinner"></div>
    </div>
    
    <template v-else>
      <!-- Connections Tab -->
      <div v-if="activeTab === 'connections'" class="tab-content">
        <div v-if="connections.length === 0" class="empty-state card">
          <p>You don't have any connections yet.</p>
          <router-link to="/alumni" class="btn btn-primary">Find Alumni</router-link>
        </div>
        
        <div v-else class="connections-grid">
          <div v-for="connection in connections" :key="connection.id" class="connection-card card">
            <router-link :to="`/profile/${getOtherUser(connection)?.id}`" class="connection-link">
              <div class="avatar">{{ getOtherUser(connection)?.first_name?.[0] || '?' }}</div>
              <div class="connection-info">
                <h3>{{ getOtherUser(connection)?.first_name }} {{ getOtherUser(connection)?.last_name }}</h3>
                <p class="text-muted" v-if="getOtherUser(connection)?.current_position">
                  {{ getOtherUser(connection)?.current_position }}
                </p>
                <p class="text-muted" v-if="getOtherUser(connection)?.current_company">
                  {{ getOtherUser(connection)?.current_company }}
                </p>
              </div>
            </router-link>
            <div class="connection-actions">
              <router-link :to="`/messages?user=${getOtherUser(connection)?.id}`" class="btn btn-secondary btn-sm">
                Message
              </router-link>
              <button @click="removeConnection(connection.id)" class="btn btn-danger btn-sm">
                Remove
              </button>
            </div>
          </div>
        </div>
      </div>
      
      <!-- Received Requests Tab -->
      <div v-if="activeTab === 'received'" class="tab-content">
        <div v-if="pendingReceived.length === 0" class="empty-state card">
          <p>No pending connection requests.</p>
        </div>
        
        <div v-else class="connections-grid">
          <div v-for="connection in pendingReceived" :key="connection.id" class="connection-card card">
            <router-link :to="`/profile/${connection.from_user?.id}`" class="connection-link">
              <div class="avatar">{{ connection.from_user?.first_name?.[0] || '?' }}</div>
              <div class="connection-info">
                <h3>{{ connection.from_user?.first_name }} {{ connection.from_user?.last_name }}</h3>
                <p class="text-muted" v-if="connection.from_user?.current_position">
                  {{ connection.from_user?.current_position }}
                </p>
              </div>
            </router-link>
            <div class="connection-actions">
              <button @click="acceptConnection(connection.id)" class="btn btn-primary btn-sm">
                Accept
              </button>
              <button @click="rejectConnection(connection.id)" class="btn btn-secondary btn-sm">
                Decline
              </button>
            </div>
          </div>
        </div>
      </div>
      
      <!-- Sent Requests Tab -->
      <div v-if="activeTab === 'sent'" class="tab-content">
        <div v-if="pendingSent.length === 0" class="empty-state card">
          <p>No pending sent requests.</p>
        </div>
        
        <div v-else class="connections-grid">
          <div v-for="connection in pendingSent" :key="connection.id" class="connection-card card">
            <router-link :to="`/profile/${connection.to_user?.id}`" class="connection-link">
              <div class="avatar">{{ connection.to_user?.first_name?.[0] || '?' }}</div>
              <div class="connection-info">
                <h3>{{ connection.to_user?.first_name }} {{ connection.to_user?.last_name }}</h3>
                <p class="text-muted" v-if="connection.to_user?.current_position">
                  {{ connection.to_user?.current_position }}
                </p>
                <span class="badge">Request Pending</span>
              </div>
            </router-link>
          </div>
        </div>
      </div>
    </template>
  </div>
</template>

<style scoped>
.connections-page {
  max-width: 900px;
  margin: 0 auto;
}

.connections-page h1 {
  margin-bottom: 1.5rem;
}

.tabs {
  display: flex;
  gap: 0.5rem;
  margin-bottom: 1.5rem;
  border-bottom: 1px solid var(--border-color);
  padding-bottom: 0.5rem;
}

.tab {
  background: none;
  border: none;
  padding: 0.75rem 1rem;
  cursor: pointer;
  font-size: 1rem;
  color: var(--text-light);
  border-radius: 8px 8px 0 0;
  transition: all 0.2s;
}

.tab:hover {
  color: var(--text-color);
  background: var(--bg-color);
}

.tab.active {
  color: var(--primary-color);
  background: var(--bg-color);
  font-weight: 500;
}

.connections-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
  gap: 1rem;
}

.connection-card {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.connection-link {
  display: flex;
  align-items: center;
  gap: 1rem;
  text-decoration: none;
  color: inherit;
}

.connection-info h3 {
  margin: 0 0 0.25rem 0;
  font-size: 1rem;
}

.connection-info p {
  margin: 0;
  font-size: 0.875rem;
}

.connection-actions {
  display: flex;
  gap: 0.5rem;
  margin-top: auto;
}

.empty-state {
  text-align: center;
  padding: 2rem;
}
</style>

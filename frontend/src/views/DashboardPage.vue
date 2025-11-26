<script setup>
import { ref, computed, onMounted } from 'vue'
import { useAuthStore } from '../stores/auth'
import { usePostStore } from '../stores/posts'
import { useEventStore } from '../stores/events'
import { connectionService } from '../services/api'

const authStore = useAuthStore()
const postStore = usePostStore()
const eventStore = useEventStore()

const user = computed(() => authStore.user)
const recentPosts = ref([])
const upcomingEvents = ref([])
const pendingConnections = ref([])
const loading = ref(true)

onMounted(async () => {
  try {
    await Promise.all([
      postStore.fetchPosts(),
      eventStore.fetchEvents({ upcoming: true }),
      connectionService.getPendingConnections()
    ]).then(([_, __, connectionsRes]) => {
      recentPosts.value = postStore.posts.slice(0, 3)
      upcomingEvents.value = eventStore.events.slice(0, 3)
      pendingConnections.value = connectionsRes.data
    })
  } catch (error) {
    console.error('Error loading dashboard:', error)
  } finally {
    loading.value = false
  }
})

const formatDate = (dateStr) => {
  return new Date(dateStr).toLocaleDateString('en-US', {
    month: 'short',
    day: 'numeric',
    year: 'numeric'
  })
}
</script>

<template>
  <div class="dashboard">
    <div class="welcome-section">
      <h1>Welcome back, {{ user?.first_name || user?.username }}!</h1>
      <p class="text-muted">Here's what's happening in your alumni network</p>
    </div>
    
    <div v-if="loading" class="loading">
      <div class="spinner"></div>
    </div>
    
    <div v-else class="dashboard-grid">
      <div class="dashboard-main">
        <section class="card mb-3">
          <div class="section-header">
            <h2>Recent Posts</h2>
            <router-link to="/feed" class="view-all">View All</router-link>
          </div>
          
          <div v-if="recentPosts.length === 0" class="empty-state">
            <p>No posts yet. Be the first to share something!</p>
            <router-link to="/feed" class="btn btn-primary btn-sm">Create Post</router-link>
          </div>
          
          <div v-else class="post-list">
            <div v-for="post in recentPosts" :key="post.id" class="post-item">
              <div class="post-header">
                <div class="avatar avatar-sm">{{ post.author?.first_name?.[0] || post.author?.username?.[0] || '?' }}</div>
                <div>
                  <strong>{{ post.author?.first_name }} {{ post.author?.last_name }}</strong>
                  <span class="post-date">{{ formatDate(post.created_at) }}</span>
                </div>
              </div>
              <p class="post-content">{{ post.content?.substring(0, 150) }}{{ post.content?.length > 150 ? '...' : '' }}</p>
            </div>
          </div>
        </section>
        
        <section class="card">
          <div class="section-header">
            <h2>Upcoming Events</h2>
            <router-link to="/events" class="view-all">View All</router-link>
          </div>
          
          <div v-if="upcomingEvents.length === 0" class="empty-state">
            <p>No upcoming events. Check back later!</p>
            <router-link to="/events" class="btn btn-primary btn-sm">Create Event</router-link>
          </div>
          
          <div v-else class="event-list">
            <div v-for="event in upcomingEvents" :key="event.id" class="event-item">
              <div class="event-date-badge">
                <span class="month">{{ new Date(event.event_date).toLocaleString('en', { month: 'short' }) }}</span>
                <span class="day">{{ new Date(event.event_date).getDate() }}</span>
              </div>
              <div class="event-info">
                <h4>{{ event.title }}</h4>
                <p class="text-muted">{{ event.location }}</p>
              </div>
            </div>
          </div>
        </section>
      </div>
      
      <div class="dashboard-sidebar">
        <section class="card mb-3">
          <h3>Profile Summary</h3>
          <div class="profile-summary">
            <div class="avatar avatar-lg">{{ user?.first_name?.[0] || user?.username?.[0] || '?' }}</div>
            <h4>{{ user?.first_name }} {{ user?.last_name }}</h4>
            <p class="text-muted">{{ user?.current_position || 'Update your profile' }}</p>
            <p class="text-muted" v-if="user?.current_company">{{ user.current_company }}</p>
            <router-link to="/profile" class="btn btn-secondary btn-sm">Edit Profile</router-link>
          </div>
        </section>
        
        <section class="card">
          <h3>Connection Requests</h3>
          <div v-if="pendingConnections.length === 0" class="empty-state">
            <p>No pending requests</p>
          </div>
          <div v-else class="connection-list">
            <div v-for="conn in pendingConnections.slice(0, 3)" :key="conn.id" class="connection-item">
              <div class="avatar avatar-sm">{{ conn.from_user?.first_name?.[0] || '?' }}</div>
              <span>{{ conn.from_user?.first_name }} {{ conn.from_user?.last_name }}</span>
            </div>
            <router-link to="/connections" class="view-all">View All</router-link>
          </div>
        </section>
      </div>
    </div>
  </div>
</template>

<style scoped>
.dashboard {
  max-width: 1000px;
  margin: 0 auto;
}

.welcome-section {
  margin-bottom: 2rem;
}

.welcome-section h1 {
  margin-bottom: 0.5rem;
}

.dashboard-grid {
  display: grid;
  grid-template-columns: 2fr 1fr;
  gap: 1.5rem;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
}

.section-header h2 {
  margin: 0;
  font-size: 1.25rem;
}

.view-all {
  font-size: 0.875rem;
}

.empty-state {
  text-align: center;
  padding: 1rem;
  color: var(--text-light);
}

.post-list, .event-list {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.post-item {
  padding: 1rem;
  background: var(--bg-color);
  border-radius: 8px;
}

.post-header {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  margin-bottom: 0.5rem;
}

.post-date {
  display: block;
  font-size: 0.75rem;
  color: var(--text-light);
}

.post-content {
  margin: 0;
  color: var(--text-color);
}

.event-item {
  display: flex;
  gap: 1rem;
  padding: 0.75rem;
  background: var(--bg-color);
  border-radius: 8px;
}

.event-date-badge {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-width: 50px;
  padding: 0.5rem;
  background: linear-gradient(135deg, var(--primary-color) 0%, var(--secondary-color) 100%);
  color: white;
  border-radius: 8px;
}

.event-date-badge .month {
  font-size: 0.7rem;
  text-transform: uppercase;
}

.event-date-badge .day {
  font-size: 1.25rem;
  font-weight: bold;
}

.event-info h4 {
  margin: 0 0 0.25rem 0;
  font-size: 0.95rem;
}

.event-info p {
  margin: 0;
  font-size: 0.8rem;
}

.profile-summary {
  text-align: center;
}

.profile-summary .avatar {
  margin: 0 auto 1rem;
}

.profile-summary h4 {
  margin: 0 0 0.25rem 0;
}

.profile-summary p {
  margin: 0 0 0.5rem 0;
}

.connection-list {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.connection-item {
  display: flex;
  align-items: center;
  gap: 0.75rem;
}

@media (max-width: 768px) {
  .dashboard-grid {
    grid-template-columns: 1fr;
  }
}
</style>

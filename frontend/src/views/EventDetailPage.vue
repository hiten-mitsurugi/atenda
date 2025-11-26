<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { eventService } from '../services/api'
import { useAuthStore } from '../stores/auth'

const route = useRoute()
const authStore = useAuthStore()

const event = ref(null)
const attendees = ref([])
const loading = ref(true)

onMounted(async () => {
  try {
    const eventId = route.params.id
    const [eventRes, attendeesRes] = await Promise.all([
      eventService.getEvent(eventId),
      eventService.getAttendees(eventId)
    ])
    event.value = eventRes.data
    attendees.value = attendeesRes.data
  } catch (error) {
    console.error('Error loading event:', error)
  } finally {
    loading.value = false
  }
})

const handleRegister = async () => {
  try {
    await eventService.registerForEvent(event.value.id)
    event.value.is_registered = !event.value.is_registered
    event.value.attendees_count += event.value.is_registered ? 1 : -1
    
    // Refresh attendees list
    const res = await eventService.getAttendees(event.value.id)
    attendees.value = res.data
  } catch (error) {
    console.error('Error registering:', error)
  }
}

const formatDate = (dateStr) => {
  return new Date(dateStr).toLocaleDateString('en-US', {
    weekday: 'long',
    year: 'numeric',
    month: 'long',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  })
}

const isUpcoming = (dateStr) => {
  return new Date(dateStr) > new Date()
}
</script>

<template>
  <div class="event-detail-page">
    <div v-if="loading" class="loading">
      <div class="spinner"></div>
    </div>
    
    <template v-else-if="event">
      <router-link to="/events" class="back-link">← Back to Events</router-link>
      
      <div class="event-header card">
        <div class="event-date-badge" :class="{ past: !isUpcoming(event.event_date) }">
          <span class="month">{{ new Date(event.event_date).toLocaleString('en', { month: 'short' }) }}</span>
          <span class="day">{{ new Date(event.event_date).getDate() }}</span>
          <span class="year">{{ new Date(event.event_date).getFullYear() }}</span>
        </div>
        
        <div class="event-info">
          <h1>{{ event.title }}</h1>
          <div class="event-meta">
            <p><strong>📅</strong> {{ formatDate(event.event_date) }}</p>
            <p><strong>📍</strong> {{ event.location }}</p>
            <p><strong>👤</strong> Organized by {{ event.organizer?.first_name }} {{ event.organizer?.last_name }}</p>
          </div>
        </div>
        
        <div class="event-actions" v-if="isUpcoming(event.event_date)">
          <button 
            @click="handleRegister"
            :class="['btn', event.is_registered ? 'btn-secondary' : 'btn-primary']"
          >
            {{ event.is_registered ? 'Cancel Registration' : 'Register for Event' }}
          </button>
        </div>
        <div v-else class="past-event-badge">
          <span class="badge">Event has ended</span>
        </div>
      </div>
      
      <div class="event-content">
        <div class="event-description card">
          <h2>About this Event</h2>
          <p>{{ event.description }}</p>
          
          <div class="event-stats">
            <div class="stat">
              <span class="stat-value">{{ event.attendees_count }}</span>
              <span class="stat-label">{{ event.attendees_count === 1 ? 'Attendee' : 'Attendees' }}</span>
            </div>
            <div class="stat" v-if="event.max_attendees">
              <span class="stat-value">{{ event.max_attendees - event.attendees_count }}</span>
              <span class="stat-label">Spots Left</span>
            </div>
          </div>
        </div>
        
        <div class="attendees-section card">
          <h2>Attendees ({{ attendees.length }})</h2>
          
          <div v-if="attendees.length === 0" class="empty-state">
            <p>No attendees yet. Be the first to register!</p>
          </div>
          
          <div v-else class="attendees-list">
            <div v-for="registration in attendees" :key="registration.id" class="attendee-item">
              <router-link :to="`/profile/${registration.user?.id}`" class="attendee-link">
                <div class="avatar avatar-sm">{{ registration.user?.first_name?.[0] || '?' }}</div>
                <div class="attendee-info">
                  <strong>{{ registration.user?.first_name }} {{ registration.user?.last_name }}</strong>
                  <span class="text-muted">{{ registration.user?.current_position || registration.user?.major || '' }}</span>
                </div>
              </router-link>
            </div>
          </div>
        </div>
      </div>
    </template>
    
    <div v-else class="card text-center">
      <p>Event not found</p>
      <router-link to="/events" class="btn btn-primary">Back to Events</router-link>
    </div>
  </div>
</template>

<style scoped>
.event-detail-page {
  max-width: 900px;
  margin: 0 auto;
}

.back-link {
  display: inline-block;
  margin-bottom: 1rem;
  color: var(--text-light);
}

.back-link:hover {
  color: var(--primary-color);
}

.event-header {
  display: flex;
  gap: 1.5rem;
  align-items: flex-start;
  margin-bottom: 1.5rem;
}

.event-date-badge {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-width: 100px;
  padding: 1rem;
  background: linear-gradient(135deg, var(--primary-color) 0%, var(--secondary-color) 100%);
  color: white;
  border-radius: 12px;
  flex-shrink: 0;
}

.event-date-badge.past {
  background: var(--text-light);
}

.event-date-badge .month {
  font-size: 0.9rem;
  text-transform: uppercase;
}

.event-date-badge .day {
  font-size: 2rem;
  font-weight: bold;
  line-height: 1;
}

.event-date-badge .year {
  font-size: 0.8rem;
}

.event-info {
  flex: 1;
}

.event-info h1 {
  margin: 0 0 0.75rem 0;
}

.event-meta p {
  margin: 0.25rem 0;
  color: var(--text-light);
}

.event-actions {
  flex-shrink: 0;
}

.past-event-badge {
  flex-shrink: 0;
}

.event-content {
  display: grid;
  grid-template-columns: 2fr 1fr;
  gap: 1.5rem;
}

.event-description h2, .attendees-section h2 {
  margin-top: 0;
}

.event-description p {
  white-space: pre-wrap;
}

.event-stats {
  display: flex;
  gap: 2rem;
  margin-top: 1.5rem;
  padding-top: 1.5rem;
  border-top: 1px solid var(--border-color);
}

.stat {
  text-align: center;
}

.stat-value {
  display: block;
  font-size: 2rem;
  font-weight: bold;
  color: var(--primary-color);
}

.stat-label {
  font-size: 0.875rem;
  color: var(--text-light);
}

.attendees-list {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.attendee-link {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  text-decoration: none;
  color: inherit;
  padding: 0.5rem;
  border-radius: 8px;
  transition: background 0.2s;
}

.attendee-link:hover {
  background: var(--bg-color);
}

.attendee-info {
  display: flex;
  flex-direction: column;
}

.attendee-info strong {
  font-size: 0.9rem;
}

.attendee-info span {
  font-size: 0.8rem;
}

.empty-state {
  text-align: center;
  padding: 1rem;
  color: var(--text-light);
}

@media (max-width: 768px) {
  .event-header {
    flex-direction: column;
  }
  
  .event-content {
    grid-template-columns: 1fr;
  }
}
</style>

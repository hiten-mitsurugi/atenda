<script setup>
import { ref, onMounted, computed } from 'vue'
import { useEventStore } from '../stores/events'
import { useAuthStore } from '../stores/auth'

const eventStore = useEventStore()
const authStore = useAuthStore()

const events = computed(() => eventStore.events)
const loading = computed(() => eventStore.loading)
const currentUser = computed(() => authStore.user)

const showCreateForm = ref(false)
const newEvent = ref({
  title: '',
  description: '',
  location: '',
  event_date: '',
  max_attendees: ''
})
const submitting = ref(false)

onMounted(() => {
  eventStore.fetchEvents()
})

const createEvent = async () => {
  submitting.value = true
  try {
    await eventStore.createEvent(newEvent.value)
    showCreateForm.value = false
    newEvent.value = {
      title: '',
      description: '',
      location: '',
      event_date: '',
      max_attendees: ''
    }
  } catch (error) {
    console.error('Error creating event:', error)
  } finally {
    submitting.value = false
  }
}

const handleRegister = async (eventId) => {
  try {
    await eventStore.registerForEvent(eventId)
  } catch (error) {
    console.error('Error registering for event:', error)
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
  <div class="events-page">
    <div class="page-header">
      <h1>Events</h1>
      <button @click="showCreateForm = !showCreateForm" class="btn btn-primary">
        {{ showCreateForm ? 'Cancel' : '+ Create Event' }}
      </button>
    </div>
    
    <div v-if="showCreateForm" class="create-event card mb-3">
      <h3>Create New Event</h3>
      <form @submit.prevent="createEvent">
        <div class="form-group">
          <label class="form-label" for="title">Event Title</label>
          <input 
            id="title"
            v-model="newEvent.title" 
            type="text" 
            class="form-control" 
            placeholder="e.g., Annual Alumni Reunion"
            required
          />
        </div>
        
        <div class="form-group">
          <label class="form-label" for="description">Description</label>
          <textarea 
            id="description"
            v-model="newEvent.description" 
            class="form-control" 
            rows="3"
            placeholder="Describe the event..."
            required
          ></textarea>
        </div>
        
        <div class="form-row">
          <div class="form-group">
            <label class="form-label" for="event_date">Date & Time</label>
            <input 
              id="event_date"
              v-model="newEvent.event_date" 
              type="datetime-local" 
              class="form-control" 
              required
            />
          </div>
          
          <div class="form-group">
            <label class="form-label" for="max_attendees">Max Attendees (optional)</label>
            <input 
              id="max_attendees"
              v-model="newEvent.max_attendees" 
              type="number" 
              class="form-control"
              min="1"
            />
          </div>
        </div>
        
        <div class="form-group">
          <label class="form-label" for="location">Location</label>
          <input 
            id="location"
            v-model="newEvent.location" 
            type="text" 
            class="form-control" 
            placeholder="Address or venue name"
            required
          />
        </div>
        
        <div class="form-actions">
          <button type="submit" class="btn btn-primary" :disabled="submitting">
            {{ submitting ? 'Creating...' : 'Create Event' }}
          </button>
        </div>
      </form>
    </div>
    
    <div v-if="loading && !events.length" class="loading">
      <div class="spinner"></div>
    </div>
    
    <div v-else-if="events.length === 0" class="empty-state card">
      <p>No events found. Create one to get started!</p>
    </div>
    
    <div v-else class="events-grid">
      <article v-for="event in events" :key="event.id" class="event-card card">
        <div class="event-date-badge" :class="{ past: !isUpcoming(event.event_date) }">
          <span class="month">{{ new Date(event.event_date).toLocaleString('en', { month: 'short' }) }}</span>
          <span class="day">{{ new Date(event.event_date).getDate() }}</span>
        </div>
        
        <div class="event-content">
          <h3>{{ event.title }}</h3>
          <p class="event-meta">
            <span>📅 {{ formatDate(event.event_date) }}</span>
            <span>📍 {{ event.location }}</span>
          </p>
          <p class="event-description">{{ event.description?.substring(0, 150) }}{{ event.description?.length > 150 ? '...' : '' }}</p>
          
          <div class="event-footer">
            <div class="event-stats">
              <span>{{ event.attendees_count }} attending</span>
              <span v-if="event.max_attendees">/ {{ event.max_attendees }} max</span>
            </div>
            
            <div class="event-actions">
              <router-link :to="`/events/${event.id}`" class="btn btn-secondary btn-sm">View Details</router-link>
              <button 
                v-if="isUpcoming(event.event_date)"
                @click="handleRegister(event.id)"
                :class="['btn', 'btn-sm', event.is_registered ? 'btn-secondary' : 'btn-primary']"
              >
                {{ event.is_registered ? 'Cancel Registration' : 'Register' }}
              </button>
            </div>
          </div>
        </div>
      </article>
    </div>
  </div>
</template>

<style scoped>
.events-page {
  max-width: 900px;
  margin: 0 auto;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;
}

.page-header h1 {
  margin: 0;
}

.create-event h3 {
  margin-top: 0;
}

.form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1rem;
}

.form-actions {
  margin-top: 1rem;
}

.events-grid {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.event-card {
  display: flex;
  gap: 1.5rem;
  padding: 1.5rem;
}

.event-date-badge {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-width: 70px;
  height: 70px;
  background: linear-gradient(135deg, var(--primary-color) 0%, var(--secondary-color) 100%);
  color: white;
  border-radius: 12px;
  flex-shrink: 0;
}

.event-date-badge.past {
  background: var(--text-light);
}

.event-date-badge .month {
  font-size: 0.8rem;
  text-transform: uppercase;
}

.event-date-badge .day {
  font-size: 1.5rem;
  font-weight: bold;
}

.event-content {
  flex: 1;
}

.event-content h3 {
  margin: 0 0 0.5rem 0;
}

.event-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 1rem;
  color: var(--text-light);
  font-size: 0.875rem;
  margin-bottom: 0.75rem;
}

.event-description {
  margin: 0 0 1rem 0;
  color: var(--text-color);
}

.event-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 1rem;
}

.event-stats {
  color: var(--text-light);
  font-size: 0.875rem;
}

.event-actions {
  display: flex;
  gap: 0.5rem;
}

.empty-state {
  text-align: center;
  padding: 2rem;
}

@media (max-width: 600px) {
  .event-card {
    flex-direction: column;
  }
  
  .form-row {
    grid-template-columns: 1fr;
  }
}
</style>

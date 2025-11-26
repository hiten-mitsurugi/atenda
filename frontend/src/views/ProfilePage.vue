<script setup>
import { ref, computed } from 'vue'
import { useAuthStore } from '../stores/auth'

const authStore = useAuthStore()

const user = computed(() => authStore.user)
const loading = computed(() => authStore.loading)

const formData = ref({})
const editing = ref(false)
const success = ref('')
const error = ref('')

const currentYear = new Date().getFullYear()
const years = Array.from({ length: 50 }, (_, i) => currentYear - i)

const startEditing = () => {
  formData.value = { ...user.value }
  editing.value = true
  success.value = ''
  error.value = ''
}

const cancelEditing = () => {
  editing.value = false
  error.value = ''
}

const saveProfile = async () => {
  error.value = ''
  success.value = ''
  
  try {
    await authStore.updateProfile(formData.value)
    editing.value = false
    success.value = 'Profile updated successfully!'
  } catch (err) {
    error.value = 'Failed to update profile. Please try again.'
  }
}
</script>

<template>
  <div class="profile-page">
    <div class="profile-header card">
      <div class="profile-avatar">
        <div class="avatar avatar-lg">{{ user?.first_name?.[0] || user?.username?.[0] || '?' }}</div>
      </div>
      <div class="profile-info">
        <h1>{{ user?.first_name }} {{ user?.last_name }}</h1>
        <p class="text-muted" v-if="user?.current_position">{{ user.current_position }}</p>
        <p class="text-muted" v-if="user?.current_company">at {{ user.current_company }}</p>
        <div class="profile-badges" v-if="user?.graduation_year || user?.major">
          <span class="badge" v-if="user?.graduation_year">Class of {{ user.graduation_year }}</span>
          <span class="badge" v-if="user?.major">{{ user.major }}</span>
        </div>
      </div>
      <button v-if="!editing" @click="startEditing" class="btn btn-primary">Edit Profile</button>
    </div>
    
    <div v-if="success" class="alert alert-success">{{ success }}</div>
    <div v-if="error" class="alert alert-error">{{ error }}</div>
    
    <div v-if="!editing" class="profile-details card">
      <h2>About</h2>
      <p v-if="user?.bio">{{ user.bio }}</p>
      <p v-else class="text-muted">No bio added yet.</p>
      
      <h3>Contact Information</h3>
      <div class="info-grid">
        <div class="info-item">
          <strong>Email</strong>
          <span>{{ user?.email }}</span>
        </div>
        <div class="info-item" v-if="user?.phone_number">
          <strong>Phone</strong>
          <span>{{ user.phone_number }}</span>
        </div>
        <div class="info-item" v-if="user?.location">
          <strong>Location</strong>
          <span>{{ user.location }}</span>
        </div>
        <div class="info-item" v-if="user?.linkedin_url">
          <strong>LinkedIn</strong>
          <a :href="user.linkedin_url" target="_blank">View Profile</a>
        </div>
      </div>
    </div>
    
    <div v-else class="profile-edit card">
      <h2>Edit Profile</h2>
      <form @submit.prevent="saveProfile">
        <div class="form-row">
          <div class="form-group">
            <label class="form-label" for="first_name">First Name</label>
            <input id="first_name" v-model="formData.first_name" type="text" class="form-control" />
          </div>
          <div class="form-group">
            <label class="form-label" for="last_name">Last Name</label>
            <input id="last_name" v-model="formData.last_name" type="text" class="form-control" />
          </div>
        </div>
        
        <div class="form-group">
          <label class="form-label" for="bio">Bio</label>
          <textarea id="bio" v-model="formData.bio" class="form-control" rows="3" placeholder="Tell us about yourself"></textarea>
        </div>
        
        <div class="form-row">
          <div class="form-group">
            <label class="form-label" for="graduation_year">Graduation Year</label>
            <select id="graduation_year" v-model="formData.graduation_year" class="form-control">
              <option value="">Select year</option>
              <option v-for="year in years" :key="year" :value="year">{{ year }}</option>
            </select>
          </div>
          <div class="form-group">
            <label class="form-label" for="major">Major/Field</label>
            <input id="major" v-model="formData.major" type="text" class="form-control" />
          </div>
        </div>
        
        <div class="form-row">
          <div class="form-group">
            <label class="form-label" for="current_company">Current Company</label>
            <input id="current_company" v-model="formData.current_company" type="text" class="form-control" />
          </div>
          <div class="form-group">
            <label class="form-label" for="current_position">Current Position</label>
            <input id="current_position" v-model="formData.current_position" type="text" class="form-control" />
          </div>
        </div>
        
        <div class="form-group">
          <label class="form-label" for="location">Location</label>
          <input id="location" v-model="formData.location" type="text" class="form-control" placeholder="City, Country" />
        </div>
        
        <div class="form-group">
          <label class="form-label" for="phone_number">Phone Number</label>
          <input id="phone_number" v-model="formData.phone_number" type="tel" class="form-control" />
        </div>
        
        <div class="form-group">
          <label class="form-label" for="linkedin_url">LinkedIn URL</label>
          <input id="linkedin_url" v-model="formData.linkedin_url" type="url" class="form-control" placeholder="https://linkedin.com/in/..." />
        </div>
        
        <div class="form-actions">
          <button type="button" @click="cancelEditing" class="btn btn-secondary">Cancel</button>
          <button type="submit" class="btn btn-primary" :disabled="loading">
            {{ loading ? 'Saving...' : 'Save Changes' }}
          </button>
        </div>
      </form>
    </div>
  </div>
</template>

<style scoped>
.profile-page {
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

.profile-details h2, .profile-edit h2 {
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

.form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1rem;
}

.form-actions {
  display: flex;
  gap: 1rem;
  justify-content: flex-end;
  margin-top: 1.5rem;
}

@media (max-width: 600px) {
  .profile-header {
    flex-direction: column;
    text-align: center;
  }
  
  .form-row {
    grid-template-columns: 1fr;
  }
}
</style>

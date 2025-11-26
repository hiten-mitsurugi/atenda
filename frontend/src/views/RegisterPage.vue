<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const authStore = useAuthStore()

const formData = ref({
  email: '',
  username: '',
  password: '',
  password_confirm: '',
  first_name: '',
  last_name: '',
  graduation_year: '',
  major: ''
})

const error = ref('')
const errors = ref({})
const loading = ref(false)

const currentYear = new Date().getFullYear()
const years = Array.from({ length: 50 }, (_, i) => currentYear - i)

const handleRegister = async () => {
  error.value = ''
  errors.value = {}
  loading.value = true
  
  try {
    await authStore.register(formData.value)
    router.push({ name: 'Dashboard' })
  } catch (err) {
    if (err.response?.data) {
      if (typeof err.response.data === 'string') {
        error.value = err.response.data
      } else {
        errors.value = err.response.data
      }
    } else {
      error.value = 'Registration failed. Please try again.'
    }
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="register-page">
    <div class="register-card card">
      <h2>Join Atenda</h2>
      <p class="text-muted mb-3">Create your alumni account</p>
      
      <div v-if="error" class="alert alert-error">
        {{ error }}
      </div>
      
      <form @submit.prevent="handleRegister">
        <div class="form-row">
          <div class="form-group">
            <label class="form-label" for="first_name">First Name</label>
            <input 
              id="first_name"
              v-model="formData.first_name" 
              type="text" 
              class="form-control" 
              placeholder="First name"
              required
            />
            <span v-if="errors.first_name" class="error-text">{{ errors.first_name[0] }}</span>
          </div>
          
          <div class="form-group">
            <label class="form-label" for="last_name">Last Name</label>
            <input 
              id="last_name"
              v-model="formData.last_name" 
              type="text" 
              class="form-control" 
              placeholder="Last name"
              required
            />
            <span v-if="errors.last_name" class="error-text">{{ errors.last_name[0] }}</span>
          </div>
        </div>
        
        <div class="form-group">
          <label class="form-label" for="username">Username</label>
          <input 
            id="username"
            v-model="formData.username" 
            type="text" 
            class="form-control" 
            placeholder="Choose a username"
            required
          />
          <span v-if="errors.username" class="error-text">{{ errors.username[0] }}</span>
        </div>
        
        <div class="form-group">
          <label class="form-label" for="email">Email</label>
          <input 
            id="email"
            v-model="formData.email" 
            type="email" 
            class="form-control" 
            placeholder="Enter your email"
            required
          />
          <span v-if="errors.email" class="error-text">{{ errors.email[0] }}</span>
        </div>
        
        <div class="form-row">
          <div class="form-group">
            <label class="form-label" for="graduation_year">Graduation Year</label>
            <select 
              id="graduation_year"
              v-model="formData.graduation_year" 
              class="form-control"
            >
              <option value="">Select year</option>
              <option v-for="year in years" :key="year" :value="year">{{ year }}</option>
            </select>
          </div>
          
          <div class="form-group">
            <label class="form-label" for="major">Major/Field</label>
            <input 
              id="major"
              v-model="formData.major" 
              type="text" 
              class="form-control" 
              placeholder="e.g., Computer Science"
            />
          </div>
        </div>
        
        <div class="form-group">
          <label class="form-label" for="password">Password</label>
          <input 
            id="password"
            v-model="formData.password" 
            type="password" 
            class="form-control" 
            placeholder="Create a password (min 8 characters)"
            required
            minlength="8"
          />
          <span v-if="errors.password" class="error-text">{{ errors.password[0] }}</span>
        </div>
        
        <div class="form-group">
          <label class="form-label" for="password_confirm">Confirm Password</label>
          <input 
            id="password_confirm"
            v-model="formData.password_confirm" 
            type="password" 
            class="form-control" 
            placeholder="Confirm your password"
            required
          />
          <span v-if="errors.password_confirm" class="error-text">{{ errors.password_confirm[0] }}</span>
          <span v-if="errors.non_field_errors" class="error-text">{{ errors.non_field_errors[0] }}</span>
        </div>
        
        <button type="submit" class="btn btn-primary btn-block" :disabled="loading">
          {{ loading ? 'Creating account...' : 'Create Account' }}
        </button>
      </form>
      
      <p class="login-link">
        Already have an account? <router-link to="/login">Sign in</router-link>
      </p>
    </div>
  </div>
</template>

<style scoped>
.register-page {
  display: flex;
  justify-content: center;
  padding: 2rem 0;
}

.register-card {
  width: 100%;
  max-width: 500px;
}

.register-card h2 {
  text-align: center;
  margin-bottom: 0.5rem;
}

.form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1rem;
}

.btn-block {
  width: 100%;
  margin-top: 1rem;
}

.login-link {
  text-align: center;
  margin-top: 1.5rem;
  margin-bottom: 0;
}

.error-text {
  color: var(--danger-color);
  font-size: 0.875rem;
  margin-top: 0.25rem;
}

@media (max-width: 480px) {
  .form-row {
    grid-template-columns: 1fr;
  }
}
</style>

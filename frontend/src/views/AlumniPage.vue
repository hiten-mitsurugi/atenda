<script setup>
import { ref, onMounted } from 'vue'
import { userService } from '../services/api'

const users = ref([])
const loading = ref(true)
const search = ref('')
const graduationYear = ref('')
const major = ref('')

const currentYear = new Date().getFullYear()
const years = Array.from({ length: 50 }, (_, i) => currentYear - i)

onMounted(() => {
  fetchAlumni()
})

const fetchAlumni = async () => {
  loading.value = true
  try {
    const params = {}
    if (search.value) params.search = search.value
    if (graduationYear.value) params.graduation_year = graduationYear.value
    if (major.value) params.major = major.value
    
    const response = await userService.getUsers(params)
    users.value = response.data
  } catch (error) {
    console.error('Error fetching alumni:', error)
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  fetchAlumni()
}

const clearFilters = () => {
  search.value = ''
  graduationYear.value = ''
  major.value = ''
  fetchAlumni()
}
</script>

<template>
  <div class="alumni-page">
    <h1>Alumni Directory</h1>
    
    <div class="filters card mb-3">
      <form @submit.prevent="handleSearch" class="filter-form">
        <div class="form-group">
          <input 
            v-model="search" 
            type="text" 
            class="form-control" 
            placeholder="Search by name or company..."
          />
        </div>
        
        <div class="form-group">
          <select v-model="graduationYear" class="form-control">
            <option value="">All Years</option>
            <option v-for="year in years" :key="year" :value="year">{{ year }}</option>
          </select>
        </div>
        
        <div class="form-group">
          <input 
            v-model="major" 
            type="text" 
            class="form-control" 
            placeholder="Major/Field..."
          />
        </div>
        
        <div class="filter-actions">
          <button type="submit" class="btn btn-primary">Search</button>
          <button type="button" @click="clearFilters" class="btn btn-secondary">Clear</button>
        </div>
      </form>
    </div>
    
    <div v-if="loading" class="loading">
      <div class="spinner"></div>
    </div>
    
    <div v-else-if="users.length === 0" class="empty-state card">
      <p>No alumni found matching your criteria.</p>
    </div>
    
    <div v-else class="alumni-grid">
      <div v-for="user in users" :key="user.id" class="alumni-card card">
        <router-link :to="`/profile/${user.id}`" class="alumni-link">
          <div class="avatar">{{ user.first_name?.[0] || user.username?.[0] || '?' }}</div>
          <div class="alumni-info">
            <h3>{{ user.first_name }} {{ user.last_name }}</h3>
            <p class="text-muted" v-if="user.current_position">{{ user.current_position }}</p>
            <p class="text-muted" v-if="user.current_company">{{ user.current_company }}</p>
            <div class="alumni-badges">
              <span class="badge" v-if="user.graduation_year">{{ user.graduation_year }}</span>
              <span class="badge" v-if="user.major">{{ user.major }}</span>
            </div>
          </div>
        </router-link>
      </div>
    </div>
  </div>
</template>

<style scoped>
.alumni-page {
  max-width: 1000px;
  margin: 0 auto;
}

.alumni-page h1 {
  margin-bottom: 1.5rem;
}

.filter-form {
  display: grid;
  grid-template-columns: 2fr 1fr 1fr auto;
  gap: 1rem;
  align-items: end;
}

.filter-actions {
  display: flex;
  gap: 0.5rem;
}

.alumni-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 1rem;
}

.alumni-card {
  transition: transform 0.2s;
}

.alumni-card:hover {
  transform: translateY(-3px);
}

.alumni-link {
  display: flex;
  align-items: center;
  gap: 1rem;
  text-decoration: none;
  color: inherit;
}

.alumni-info {
  flex: 1;
}

.alumni-info h3 {
  margin: 0 0 0.25rem 0;
  font-size: 1rem;
}

.alumni-info p {
  margin: 0;
  font-size: 0.875rem;
}

.alumni-badges {
  display: flex;
  gap: 0.5rem;
  margin-top: 0.5rem;
  flex-wrap: wrap;
}

.empty-state {
  text-align: center;
  padding: 2rem;
}

@media (max-width: 768px) {
  .filter-form {
    grid-template-columns: 1fr;
  }
}
</style>

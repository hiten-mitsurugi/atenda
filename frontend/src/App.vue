<script setup>
import { computed } from 'vue'
import { useAuthStore } from './stores/auth'
import { useRouter } from 'vue-router'

const authStore = useAuthStore()
const router = useRouter()

const isLoggedIn = computed(() => authStore.isLoggedIn)
const user = computed(() => authStore.user)

const logout = async () => {
  await authStore.logout()
  router.push({ name: 'Home' })
}
</script>

<template>
  <div class="app">
    <header class="navbar">
      <div class="container">
        <router-link to="/" class="logo">
          <h1>Atenda</h1>
        </router-link>
        
        <nav class="nav-links" v-if="isLoggedIn">
          <router-link to="/dashboard">Dashboard</router-link>
          <router-link to="/feed">Feed</router-link>
          <router-link to="/events">Events</router-link>
          <router-link to="/alumni">Alumni</router-link>
          <router-link to="/connections">Connections</router-link>
          <router-link to="/messages">Messages</router-link>
        </nav>
        
        <div class="auth-links">
          <template v-if="isLoggedIn">
            <router-link to="/profile" class="profile-link">
              {{ user?.first_name || user?.username || 'Profile' }}
            </router-link>
            <button @click="logout" class="btn btn-secondary">Logout</button>
          </template>
          <template v-else>
            <router-link to="/login" class="btn btn-secondary">Login</router-link>
            <router-link to="/register" class="btn btn-primary">Sign Up</router-link>
          </template>
        </div>
      </div>
    </header>
    
    <main class="main-content">
      <router-view />
    </main>
    
    <footer class="footer">
      <div class="container">
        <p>&copy; 2024 Atenda - Alumni Social Network & Management System</p>
      </div>
    </footer>
  </div>
</template>

<style scoped>
.app {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.navbar {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 1rem 0;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
}

.navbar .container {
  display: flex;
  justify-content: space-between;
  align-items: center;
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 1rem;
}

.logo {
  text-decoration: none;
  color: white;
}

.logo h1 {
  margin: 0;
  font-size: 1.5rem;
}

.nav-links {
  display: flex;
  gap: 1.5rem;
}

.nav-links a {
  color: rgba(255, 255, 255, 0.9);
  text-decoration: none;
  font-weight: 500;
  transition: color 0.2s;
}

.nav-links a:hover,
.nav-links a.router-link-active {
  color: white;
}

.auth-links {
  display: flex;
  gap: 0.75rem;
  align-items: center;
}

.profile-link {
  color: white;
  text-decoration: none;
  font-weight: 500;
}

.main-content {
  flex: 1;
  padding: 2rem 1rem;
  max-width: 1200px;
  margin: 0 auto;
  width: 100%;
}

.footer {
  background: #333;
  color: white;
  text-align: center;
  padding: 1rem;
}

.footer .container {
  max-width: 1200px;
  margin: 0 auto;
}

.btn {
  padding: 0.5rem 1rem;
  border-radius: 6px;
  font-weight: 500;
  text-decoration: none;
  cursor: pointer;
  border: none;
  transition: all 0.2s;
}

.btn-primary {
  background: white;
  color: #667eea;
}

.btn-primary:hover {
  background: #f0f0f0;
}

.btn-secondary {
  background: rgba(255, 255, 255, 0.2);
  color: white;
}

.btn-secondary:hover {
  background: rgba(255, 255, 255, 0.3);
}
</style>

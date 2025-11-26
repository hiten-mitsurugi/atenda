<script setup>
import { computed } from 'vue'
import { useAuthStore } from '../stores/auth'

const authStore = useAuthStore()
const isLoggedIn = computed(() => authStore.isLoggedIn)
</script>

<template>
  <div class="home-page">
    <section class="hero">
      <h1>Welcome to Atenda</h1>
      <p class="hero-subtitle">Connect with fellow alumni, share experiences, and grow together</p>
      
      <div class="hero-actions" v-if="!isLoggedIn">
        <router-link to="/register" class="btn btn-primary btn-lg">Get Started</router-link>
        <router-link to="/login" class="btn btn-secondary btn-lg">Sign In</router-link>
      </div>
      <div class="hero-actions" v-else>
        <router-link to="/dashboard" class="btn btn-primary btn-lg">Go to Dashboard</router-link>
      </div>
    </section>
    
    <section class="features">
      <h2>What Atenda Offers</h2>
      <div class="features-grid">
        <div class="feature-card card">
          <div class="feature-icon">🎓</div>
          <h3>Alumni Network</h3>
          <p>Connect with graduates from your institution across different years and programs.</p>
        </div>
        
        <div class="feature-card card">
          <div class="feature-icon">📰</div>
          <h3>Social Feed</h3>
          <p>Share updates, achievements, and experiences with your alumni community.</p>
        </div>
        
        <div class="feature-card card">
          <div class="feature-icon">📅</div>
          <h3>Events</h3>
          <p>Discover and attend alumni events, reunions, and networking opportunities.</p>
        </div>
        
        <div class="feature-card card">
          <div class="feature-icon">💬</div>
          <h3>Messaging</h3>
          <p>Connect directly with other alumni through private messaging.</p>
        </div>
        
        <div class="feature-card card">
          <div class="feature-icon">🤝</div>
          <h3>Connections</h3>
          <p>Build your professional network with fellow alumni.</p>
        </div>
        
        <div class="feature-card card">
          <div class="feature-icon">👤</div>
          <h3>Profiles</h3>
          <p>Showcase your career journey and achievements to the community.</p>
        </div>
      </div>
    </section>
  </div>
</template>

<style scoped>
.home-page {
  max-width: 1000px;
  margin: 0 auto;
}

.hero {
  text-align: center;
  padding: 3rem 1rem;
}

.hero h1 {
  font-size: 3rem;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  margin-bottom: 1rem;
}

.hero-subtitle {
  font-size: 1.25rem;
  color: var(--text-light);
  margin-bottom: 2rem;
}

.hero-actions {
  display: flex;
  gap: 1rem;
  justify-content: center;
  flex-wrap: wrap;
}

.btn-lg {
  padding: 1rem 2rem;
  font-size: 1.1rem;
}

.features {
  padding: 2rem 1rem;
}

.features h2 {
  text-align: center;
  margin-bottom: 2rem;
}

.features-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 1.5rem;
}

.feature-card {
  text-align: center;
  transition: transform 0.2s;
}

.feature-card:hover {
  transform: translateY(-5px);
}

.feature-icon {
  font-size: 3rem;
  margin-bottom: 1rem;
}

.feature-card h3 {
  margin-bottom: 0.5rem;
}

.feature-card p {
  color: var(--text-light);
  margin: 0;
}
</style>

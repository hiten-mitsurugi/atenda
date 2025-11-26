<script setup>
import { ref, onMounted, computed } from 'vue'
import { usePostStore } from '../stores/posts'
import { useAuthStore } from '../stores/auth'

const postStore = usePostStore()
const authStore = useAuthStore()

const posts = computed(() => postStore.posts)
const loading = computed(() => postStore.loading)
const currentUser = computed(() => authStore.user)

const newPostContent = ref('')
const submitting = ref(false)
const newComment = ref({})

onMounted(() => {
  postStore.fetchPosts()
})

const createPost = async () => {
  if (!newPostContent.value.trim()) return
  
  submitting.value = true
  try {
    await postStore.createPost({ content: newPostContent.value })
    newPostContent.value = ''
  } catch (error) {
    console.error('Error creating post:', error)
  } finally {
    submitting.value = false
  }
}

const handleLike = async (postId) => {
  try {
    await postStore.likePost(postId)
  } catch (error) {
    console.error('Error liking post:', error)
  }
}

const addComment = async (postId) => {
  const content = newComment.value[postId]
  if (!content?.trim()) return
  
  try {
    await postStore.addComment(postId, content)
    newComment.value[postId] = ''
  } catch (error) {
    console.error('Error adding comment:', error)
  }
}

const deletePost = async (postId) => {
  if (!confirm('Are you sure you want to delete this post?')) return
  
  try {
    await postStore.deletePost(postId)
  } catch (error) {
    console.error('Error deleting post:', error)
  }
}

const formatDate = (dateStr) => {
  const date = new Date(dateStr)
  const now = new Date()
  const diff = (now - date) / 1000
  
  if (diff < 60) return 'Just now'
  if (diff < 3600) return `${Math.floor(diff / 60)}m ago`
  if (diff < 86400) return `${Math.floor(diff / 3600)}h ago`
  return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' })
}
</script>

<template>
  <div class="feed-page">
    <h1>Feed</h1>
    
    <div class="create-post card mb-3">
      <h3>Share an update</h3>
      <form @submit.prevent="createPost">
        <textarea 
          v-model="newPostContent" 
          class="form-control" 
          placeholder="What's on your mind?"
          rows="3"
        ></textarea>
        <div class="post-actions">
          <button type="submit" class="btn btn-primary" :disabled="submitting || !newPostContent.trim()">
            {{ submitting ? 'Posting...' : 'Post' }}
          </button>
        </div>
      </form>
    </div>
    
    <div v-if="loading && !posts.length" class="loading">
      <div class="spinner"></div>
    </div>
    
    <div v-else-if="posts.length === 0" class="empty-state card">
      <p>No posts yet. Be the first to share something!</p>
    </div>
    
    <div v-else class="posts-list">
      <article v-for="post in posts" :key="post.id" class="post-card card">
        <div class="post-header">
          <router-link :to="`/profile/${post.author?.id}`" class="author-link">
            <div class="avatar">{{ post.author?.first_name?.[0] || post.author?.username?.[0] || '?' }}</div>
            <div class="author-info">
              <strong>{{ post.author?.first_name }} {{ post.author?.last_name }}</strong>
              <span class="post-meta">
                {{ post.author?.current_position || post.author?.major || '' }}
                · {{ formatDate(post.created_at) }}
              </span>
            </div>
          </router-link>
          <button 
            v-if="post.author?.id === currentUser?.id"
            @click="deletePost(post.id)" 
            class="delete-btn"
            title="Delete post"
          >
            ×
          </button>
        </div>
        
        <div class="post-content">
          <p>{{ post.content }}</p>
        </div>
        
        <div class="post-stats">
          <span>{{ post.likes_count }} likes</span>
          <span>{{ post.comments?.length || 0 }} comments</span>
        </div>
        
        <div class="post-interactions">
          <button 
            @click="handleLike(post.id)" 
            :class="['interaction-btn', { liked: post.is_liked }]"
          >
            {{ post.is_liked ? '❤️' : '🤍' }} Like
          </button>
          <button class="interaction-btn" @click="$refs[`comment-${post.id}`]?.[0]?.focus()">
            💬 Comment
          </button>
        </div>
        
        <div class="comments-section" v-if="post.comments?.length > 0">
          <div v-for="comment in post.comments" :key="comment.id" class="comment">
            <div class="avatar avatar-sm">{{ comment.author?.first_name?.[0] || '?' }}</div>
            <div class="comment-content">
              <strong>{{ comment.author?.first_name }} {{ comment.author?.last_name }}</strong>
              <p>{{ comment.content }}</p>
            </div>
          </div>
        </div>
        
        <div class="add-comment">
          <input 
            :ref="`comment-${post.id}`"
            v-model="newComment[post.id]" 
            type="text" 
            class="form-control"
            placeholder="Write a comment..."
            @keyup.enter="addComment(post.id)"
          />
          <button 
            @click="addComment(post.id)" 
            class="btn btn-primary btn-sm"
            :disabled="!newComment[post.id]?.trim()"
          >
            Post
          </button>
        </div>
      </article>
    </div>
  </div>
</template>

<style scoped>
.feed-page {
  max-width: 700px;
  margin: 0 auto;
}

.feed-page h1 {
  margin-bottom: 1.5rem;
}

.create-post h3 {
  margin-top: 0;
  margin-bottom: 1rem;
}

.post-actions {
  display: flex;
  justify-content: flex-end;
  margin-top: 1rem;
}

.posts-list {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.post-card {
  padding: 1.5rem;
}

.post-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 1rem;
}

.author-link {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  text-decoration: none;
  color: inherit;
}

.author-info {
  display: flex;
  flex-direction: column;
}

.post-meta {
  font-size: 0.8rem;
  color: var(--text-light);
}

.delete-btn {
  background: none;
  border: none;
  font-size: 1.5rem;
  color: var(--text-light);
  cursor: pointer;
  padding: 0;
  line-height: 1;
}

.delete-btn:hover {
  color: var(--danger-color);
}

.post-content p {
  margin: 0;
  white-space: pre-wrap;
}

.post-stats {
  display: flex;
  gap: 1rem;
  padding: 0.75rem 0;
  border-top: 1px solid var(--border-color);
  border-bottom: 1px solid var(--border-color);
  font-size: 0.875rem;
  color: var(--text-light);
  margin-top: 1rem;
}

.post-interactions {
  display: flex;
  gap: 1rem;
  padding: 0.5rem 0;
}

.interaction-btn {
  background: none;
  border: none;
  padding: 0.5rem 1rem;
  cursor: pointer;
  border-radius: 4px;
  transition: background 0.2s;
}

.interaction-btn:hover {
  background: var(--bg-color);
}

.interaction-btn.liked {
  color: var(--danger-color);
}

.comments-section {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
  padding: 1rem 0;
  border-top: 1px solid var(--border-color);
}

.comment {
  display: flex;
  gap: 0.75rem;
}

.comment-content {
  background: var(--bg-color);
  padding: 0.5rem 0.75rem;
  border-radius: 8px;
  flex: 1;
}

.comment-content strong {
  display: block;
  font-size: 0.875rem;
}

.comment-content p {
  margin: 0.25rem 0 0 0;
  font-size: 0.9rem;
}

.add-comment {
  display: flex;
  gap: 0.5rem;
  margin-top: 0.5rem;
}

.add-comment input {
  flex: 1;
}

.empty-state {
  text-align: center;
  padding: 2rem;
}
</style>

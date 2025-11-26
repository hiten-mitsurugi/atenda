<script setup>
import { ref, onMounted, computed, watch } from 'vue'
import { useRoute } from 'vue-router'
import { messageService, userService, connectionService } from '../services/api'
import { useAuthStore } from '../stores/auth'

const route = useRoute()
const authStore = useAuthStore()
const currentUser = computed(() => authStore.user)

const conversations = ref([])
const selectedUser = ref(null)
const messages = ref([])
const newMessage = ref('')
const loading = ref(true)
const sendingMessage = ref(false)
const connections = ref([])

onMounted(async () => {
  await fetchConversations()
  
  // Check if there's a user query param
  const userId = route.query.user
  if (userId) {
    await selectUserById(userId)
  }
})

const fetchConversations = async () => {
  loading.value = true
  try {
    // Get all connections to show who we can message
    const connectionsRes = await connectionService.getConnections()
    connections.value = connectionsRes.data.filter(c => c.status === 'accepted')
    
    // Get all messages to create conversation list
    const messagesRes = await messageService.getMessages()
    const allMessages = messagesRes.data
    
    // Group messages by conversation partner
    const conversationMap = new Map()
    allMessages.forEach(msg => {
      const otherId = msg.sender.id === currentUser.value?.id 
        ? msg.recipient.id 
        : msg.sender.id
      const other = msg.sender.id === currentUser.value?.id 
        ? msg.recipient 
        : msg.sender
      
      if (!conversationMap.has(otherId)) {
        conversationMap.set(otherId, {
          user: other,
          lastMessage: msg,
          unread: !msg.read && msg.recipient.id === currentUser.value?.id
        })
      }
    })
    
    conversations.value = Array.from(conversationMap.values())
  } catch (error) {
    console.error('Error fetching conversations:', error)
  } finally {
    loading.value = false
  }
}

const selectUserById = async (userId) => {
  try {
    const response = await userService.getUser(userId)
    selectedUser.value = response.data
    await loadMessages(userId)
  } catch (error) {
    console.error('Error loading user:', error)
  }
}

const selectConversation = async (conversation) => {
  selectedUser.value = conversation.user
  await loadMessages(conversation.user.id)
}

const loadMessages = async (userId) => {
  try {
    const response = await messageService.getConversation(userId)
    messages.value = response.data
  } catch (error) {
    console.error('Error loading messages:', error)
  }
}

const sendMessage = async () => {
  if (!newMessage.value.trim() || !selectedUser.value) return
  
  sendingMessage.value = true
  try {
    await messageService.sendMessage(selectedUser.value.id, newMessage.value)
    newMessage.value = ''
    await loadMessages(selectedUser.value.id)
    await fetchConversations()
  } catch (error) {
    console.error('Error sending message:', error)
  } finally {
    sendingMessage.value = false
  }
}

const getOtherUser = (connection) => {
  if (connection.from_user?.id === currentUser.value?.id) {
    return connection.to_user
  }
  return connection.from_user
}

const formatTime = (dateStr) => {
  const date = new Date(dateStr)
  const now = new Date()
  const diffDays = Math.floor((now - date) / (1000 * 60 * 60 * 24))
  
  if (diffDays === 0) {
    return date.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' })
  } else if (diffDays === 1) {
    return 'Yesterday'
  } else if (diffDays < 7) {
    return date.toLocaleDateString('en-US', { weekday: 'short' })
  }
  return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' })
}

// Auto-scroll to bottom of messages
watch(messages, () => {
  setTimeout(() => {
    const container = document.querySelector('.messages-list')
    if (container) {
      container.scrollTop = container.scrollHeight
    }
  }, 100)
}, { deep: true })
</script>

<template>
  <div class="messages-page">
    <h1>Messages</h1>
    
    <div class="messages-container card">
      <div class="conversations-sidebar">
        <h3>Conversations</h3>
        
        <div v-if="loading" class="loading">
          <div class="spinner"></div>
        </div>
        
        <div v-else-if="conversations.length === 0 && connections.length === 0" class="empty-sidebar">
          <p>Connect with alumni to start messaging</p>
          <router-link to="/alumni" class="btn btn-primary btn-sm">Find Alumni</router-link>
        </div>
        
        <div v-else class="conversation-list">
          <!-- Existing conversations -->
          <div 
            v-for="conv in conversations" 
            :key="conv.user.id" 
            :class="['conversation-item', { active: selectedUser?.id === conv.user.id, unread: conv.unread }]"
            @click="selectConversation(conv)"
          >
            <div class="avatar avatar-sm">{{ conv.user.first_name?.[0] || '?' }}</div>
            <div class="conv-info">
              <strong>{{ conv.user.first_name }} {{ conv.user.last_name }}</strong>
              <p>{{ conv.lastMessage.content.substring(0, 30) }}{{ conv.lastMessage.content.length > 30 ? '...' : '' }}</p>
            </div>
            <span class="conv-time">{{ formatTime(conv.lastMessage.created_at) }}</span>
          </div>
          
          <!-- Connections without conversations -->
          <div v-if="connections.length > 0" class="new-conversation-section">
            <small>Start new conversation</small>
            <div 
              v-for="connection in connections" 
              :key="`conn-${connection.id}`"
              :class="['conversation-item', { active: selectedUser?.id === getOtherUser(connection)?.id }]"
              @click="selectUserById(getOtherUser(connection)?.id)"
              v-show="!conversations.find(c => c.user.id === getOtherUser(connection)?.id)"
            >
              <div class="avatar avatar-sm">{{ getOtherUser(connection)?.first_name?.[0] || '?' }}</div>
              <div class="conv-info">
                <strong>{{ getOtherUser(connection)?.first_name }} {{ getOtherUser(connection)?.last_name }}</strong>
                <p class="text-muted">Start a conversation</p>
              </div>
            </div>
          </div>
        </div>
      </div>
      
      <div class="messages-main">
        <template v-if="selectedUser">
          <div class="message-header">
            <div class="avatar avatar-sm">{{ selectedUser.first_name?.[0] || '?' }}</div>
            <div>
              <strong>{{ selectedUser.first_name }} {{ selectedUser.last_name }}</strong>
              <span class="text-muted" v-if="selectedUser.current_position"> · {{ selectedUser.current_position }}</span>
            </div>
          </div>
          
          <div class="messages-list">
            <div 
              v-for="message in messages" 
              :key="message.id" 
              :class="['message', { sent: message.sender.id === currentUser?.id }]"
            >
              <div class="message-bubble">
                <p>{{ message.content }}</p>
                <span class="message-time">{{ formatTime(message.created_at) }}</span>
              </div>
            </div>
            
            <div v-if="messages.length === 0" class="empty-messages">
              <p>No messages yet. Say hi!</p>
            </div>
          </div>
          
          <form @submit.prevent="sendMessage" class="message-input">
            <input 
              v-model="newMessage" 
              type="text" 
              class="form-control" 
              placeholder="Type a message..."
            />
            <button type="submit" class="btn btn-primary" :disabled="sendingMessage || !newMessage.trim()">
              Send
            </button>
          </form>
        </template>
        
        <div v-else class="no-conversation">
          <p>Select a conversation to start messaging</p>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.messages-page {
  max-width: 1000px;
  margin: 0 auto;
}

.messages-page h1 {
  margin-bottom: 1.5rem;
}

.messages-container {
  display: grid;
  grid-template-columns: 300px 1fr;
  height: 600px;
  padding: 0;
  overflow: hidden;
}

.conversations-sidebar {
  border-right: 1px solid var(--border-color);
  display: flex;
  flex-direction: column;
}

.conversations-sidebar h3 {
  margin: 0;
  padding: 1rem;
  border-bottom: 1px solid var(--border-color);
}

.conversation-list {
  flex: 1;
  overflow-y: auto;
}

.conversation-item {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding: 1rem;
  cursor: pointer;
  border-bottom: 1px solid var(--border-color);
  transition: background 0.2s;
}

.conversation-item:hover {
  background: var(--bg-color);
}

.conversation-item.active {
  background: var(--bg-color);
  border-left: 3px solid var(--primary-color);
}

.conversation-item.unread {
  font-weight: 600;
}

.conv-info {
  flex: 1;
  min-width: 0;
}

.conv-info strong {
  display: block;
  font-size: 0.9rem;
}

.conv-info p {
  margin: 0;
  font-size: 0.8rem;
  color: var(--text-light);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.conv-time {
  font-size: 0.75rem;
  color: var(--text-light);
}

.new-conversation-section {
  padding: 0.5rem;
  border-top: 1px solid var(--border-color);
}

.new-conversation-section small {
  display: block;
  padding: 0.5rem;
  color: var(--text-light);
}

.messages-main {
  display: flex;
  flex-direction: column;
}

.message-header {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding: 1rem;
  border-bottom: 1px solid var(--border-color);
}

.messages-list {
  flex: 1;
  overflow-y: auto;
  padding: 1rem;
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.message {
  display: flex;
}

.message.sent {
  justify-content: flex-end;
}

.message-bubble {
  max-width: 70%;
  padding: 0.75rem 1rem;
  border-radius: 12px;
  background: var(--bg-color);
}

.message.sent .message-bubble {
  background: linear-gradient(135deg, var(--primary-color) 0%, var(--secondary-color) 100%);
  color: white;
}

.message-bubble p {
  margin: 0;
}

.message-time {
  display: block;
  font-size: 0.7rem;
  margin-top: 0.25rem;
  opacity: 0.7;
}

.message-input {
  display: flex;
  gap: 0.5rem;
  padding: 1rem;
  border-top: 1px solid var(--border-color);
}

.message-input input {
  flex: 1;
}

.no-conversation, .empty-messages, .empty-sidebar {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  color: var(--text-light);
  text-align: center;
  padding: 2rem;
}

@media (max-width: 768px) {
  .messages-container {
    grid-template-columns: 1fr;
    height: auto;
  }
  
  .conversations-sidebar {
    border-right: none;
    border-bottom: 1px solid var(--border-color);
    max-height: 300px;
  }
}
</style>

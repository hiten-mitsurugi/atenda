import axios from 'axios';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add auth token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Token ${token}`;
  }
  return config;
});

// Auth endpoints
export const authService = {
  login: (email, password) => api.post('/auth/login/', { email, password }),
  register: (data) => api.post('/auth/register/', data),
  logout: () => api.post('/auth/logout/'),
};

// User endpoints
export const userService = {
  getMe: () => api.get('/users/me/'),
  getUsers: (params) => api.get('/users/', { params }),
  getUser: (id) => api.get(`/users/${id}/`),
  updateProfile: (data) => api.patch('/users/update_profile/', data),
};

// Post endpoints
export const postService = {
  getPosts: (params) => api.get('/posts/', { params }),
  getPost: (id) => api.get(`/posts/${id}/`),
  createPost: (data) => api.post('/posts/', data),
  updatePost: (id, data) => api.patch(`/posts/${id}/`, data),
  deletePost: (id) => api.delete(`/posts/${id}/`),
  likePost: (id) => api.post(`/posts/${id}/like/`),
  addComment: (id, content) => api.post(`/posts/${id}/comment/`, { content }),
};

// Event endpoints
export const eventService = {
  getEvents: (params) => api.get('/events/', { params }),
  getEvent: (id) => api.get(`/events/${id}/`),
  createEvent: (data) => api.post('/events/', data),
  updateEvent: (id, data) => api.patch(`/events/${id}/`, data),
  deleteEvent: (id) => api.delete(`/events/${id}/`),
  registerForEvent: (id) => api.post(`/events/${id}/register/`),
  getAttendees: (id) => api.get(`/events/${id}/attendees/`),
};

// Connection endpoints
export const connectionService = {
  getConnections: () => api.get('/connections/'),
  getPendingConnections: () => api.get('/connections/pending/'),
  createConnection: (toUserId) => api.post('/connections/', { to_user: toUserId }),
  acceptConnection: (id) => api.post(`/connections/${id}/accept/`),
  rejectConnection: (id) => api.post(`/connections/${id}/reject/`),
  deleteConnection: (id) => api.delete(`/connections/${id}/`),
};

// Message endpoints
export const messageService = {
  getMessages: () => api.get('/messages/'),
  getConversation: (userId) => api.get('/messages/conversation/', { params: { user_id: userId } }),
  sendMessage: (recipientId, content) => api.post('/messages/', { recipient: recipientId, content }),
  getUnreadCount: () => api.get('/messages/unread/'),
};

export default api;

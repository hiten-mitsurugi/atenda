import { defineStore } from 'pinia';
import { postService } from '../services/api';

export const usePostStore = defineStore('posts', {
  state: () => ({
    posts: [],
    currentPost: null,
    loading: false,
    error: null,
  }),

  actions: {
    async fetchPosts(params = {}) {
      this.loading = true;
      try {
        const response = await postService.getPosts(params);
        this.posts = response.data;
        return response.data;
      } catch (error) {
        this.error = error.message;
        throw error;
      } finally {
        this.loading = false;
      }
    },

    async fetchPost(id) {
      this.loading = true;
      try {
        const response = await postService.getPost(id);
        this.currentPost = response.data;
        return response.data;
      } catch (error) {
        this.error = error.message;
        throw error;
      } finally {
        this.loading = false;
      }
    },

    async createPost(data) {
      this.loading = true;
      try {
        const response = await postService.createPost(data);
        this.posts.unshift(response.data);
        return response.data;
      } catch (error) {
        this.error = error.message;
        throw error;
      } finally {
        this.loading = false;
      }
    },

    async likePost(id) {
      try {
        await postService.likePost(id);
        const post = this.posts.find(p => p.id === id);
        if (post) {
          post.is_liked = !post.is_liked;
          post.likes_count += post.is_liked ? 1 : -1;
        }
      } catch (error) {
        this.error = error.message;
        throw error;
      }
    },

    async addComment(postId, content) {
      try {
        const response = await postService.addComment(postId, content);
        const post = this.posts.find(p => p.id === postId);
        if (post) {
          post.comments.push(response.data);
        }
        return response.data;
      } catch (error) {
        this.error = error.message;
        throw error;
      }
    },

    async deletePost(id) {
      try {
        await postService.deletePost(id);
        this.posts = this.posts.filter(p => p.id !== id);
      } catch (error) {
        this.error = error.message;
        throw error;
      }
    },
  },
});

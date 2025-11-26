import { defineStore } from 'pinia';
import { eventService } from '../services/api';

export const useEventStore = defineStore('events', {
  state: () => ({
    events: [],
    currentEvent: null,
    loading: false,
    error: null,
  }),

  actions: {
    async fetchEvents(params = {}) {
      this.loading = true;
      try {
        const response = await eventService.getEvents(params);
        this.events = response.data;
        return response.data;
      } catch (error) {
        this.error = error.message;
        throw error;
      } finally {
        this.loading = false;
      }
    },

    async fetchEvent(id) {
      this.loading = true;
      try {
        const response = await eventService.getEvent(id);
        this.currentEvent = response.data;
        return response.data;
      } catch (error) {
        this.error = error.message;
        throw error;
      } finally {
        this.loading = false;
      }
    },

    async createEvent(data) {
      this.loading = true;
      try {
        const response = await eventService.createEvent(data);
        this.events.unshift(response.data);
        return response.data;
      } catch (error) {
        this.error = error.message;
        throw error;
      } finally {
        this.loading = false;
      }
    },

    async registerForEvent(id) {
      try {
        const response = await eventService.registerForEvent(id);
        const event = this.events.find(e => e.id === id);
        if (event) {
          event.is_registered = !event.is_registered;
          event.attendees_count += event.is_registered ? 1 : -1;
        }
        return response.data;
      } catch (error) {
        this.error = error.message;
        throw error;
      }
    },

    async deleteEvent(id) {
      try {
        await eventService.deleteEvent(id);
        this.events = this.events.filter(e => e.id !== id);
      } catch (error) {
        this.error = error.message;
        throw error;
      }
    },
  },
});

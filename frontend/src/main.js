/**
 * Main Entry Point
 * Initializes the application
 */

import './styles/main.css';
import { initRouter } from './router.js';

// Initialize the application
document.addEventListener('DOMContentLoaded', () => {
  console.log('Agent Council Frontend initialized');

  // Initialize router
  initRouter();
});

// Handle visibility change (pause/resume streams)
document.addEventListener('visibilitychange', () => {
  if (document.hidden) {
    console.log('Page hidden - pausing streams');
    // Streams will handle reconnection automatically
  } else {
    console.log('Page visible - resuming streams');
  }
});

// Handle errors globally
window.addEventListener('error', (event) => {
  console.error('Global error:', event.error);
});

window.addEventListener('unhandledrejection', (event) => {
  console.error('Unhandled promise rejection:', event.reason);
});
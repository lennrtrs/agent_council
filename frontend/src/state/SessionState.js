/**
 * Session State Management
 * Simple observable state pattern for managing session data
 */

export class SessionState {
  constructor() {
    this.sessionId = null;
    this.messages = [];
    this.status = 'idle'; // idle, connecting, connected, completed, error
    this.error = null;
    this.listeners = [];
  }

  /**
   * Set the session ID
   */
  setSessionId(id) {
    this.sessionId = id;
    this.notify();
  }

  /**
   * Add a message to the list
   */
  addMessage(message) {
    this.messages.push(message);
    this.notify();
  }

  /**
   * Set multiple messages at once (for loading completed sessions)
   */
  setMessages(messages) {
    this.messages = messages;
    this.notify();
  }

  /**
   * Set the connection status
   */
  setStatus(status) {
    this.status = status;
    this.notify();
  }

  /**
   * Set an error
   */
  setError(error) {
    this.error = error;
    this.status = 'error';
    this.notify();
  }

  /**
   * Clear error
   */
  clearError() {
    this.error = null;
    if (this.status === 'error') {
      this.status = 'idle';
    }
    this.notify();
  }

  /**
   * Reset all state
   */
  reset() {
    this.sessionId = null;
    this.messages = [];
    this.status = 'idle';
    this.error = null;
    this.notify();
  }

  /**
   * Subscribe to state changes
   * @param {Function} listener - Callback function
   * @returns {Function} Unsubscribe function
   */
  subscribe(listener) {
    this.listeners.push(listener);

    // Return unsubscribe function
    return () => {
      this.listeners = this.listeners.filter(l => l !== listener);
    };
  }

  /**
   * Notify all listeners of state change
   */
  notify() {
    this.listeners.forEach(listener => {
      try {
        listener(this);
      } catch (error) {
        console.error('Error in state listener:', error);
      }
    });
  }

  /**
   * Get current state snapshot
   */
  getState() {
    return {
      sessionId: this.sessionId,
      messages: [...this.messages],
      status: this.status,
      error: this.error,
    };
  }
}

// Export singleton instance
export const sessionState = new SessionState();
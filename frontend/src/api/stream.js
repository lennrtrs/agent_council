/**
 * Server-Sent Events (SSE) Stream Handler
 * Handles real-time message streaming from the backend
 */

export class SessionStream {
  constructor(sessionId, options = {}) {
    this.sessionId = sessionId;
    this.eventSource = null;
    this.onMessage = null;
    this.onComplete = null;
    this.onError = null;
    this.maxRetries = options.maxRetries || 3;
    this.retryDelay = options.retryDelay || 2000;
    this.retryCount = 0;
    this.isManuallyDisconnected = false;
  }

  /**
   * Connect to the SSE stream
   */
  connect() {
    if (this.eventSource) {
      console.warn('Stream already connected');
      return;
    }

    const url = `/api/v1/sessions/${this.sessionId}/stream`;
    console.log(`Connecting to stream: ${url}`);

    this.eventSource = new EventSource(url);
    this.isManuallyDisconnected = false;

    // Handle 'message' events (agent messages)
    this.eventSource.addEventListener('message', (event) => {
      try {
        const message = JSON.parse(event.data);
        console.log('Received message:', message);

        if (this.onMessage) {
          this.onMessage(message);
        }

        // Reset retry count on successful message
        this.retryCount = 0;
      } catch (error) {
        console.error('Error parsing message:', error);
      }
    });

    // Handle 'complete' event (session completed)
    this.eventSource.addEventListener('complete', (event) => {
      try {
        const data = JSON.parse(event.data);
        console.log('Session completed:', data);

        if (this.onComplete) {
          this.onComplete(data);
        }

        this.disconnect();
      } catch (error) {
        console.error('Error parsing complete event:', error);
      }
    });

    // Handle 'error' event (from backend)
    this.eventSource.addEventListener('error', (event) => {
      try {
        const errorData = JSON.parse(event.data);
        console.error('Stream error event:', errorData);

        if (this.onError) {
          this.onError(new Error(errorData.message || 'Stream error'));
        }

        this.disconnect();
      } catch (error) {
        // This is a connection error, not a message error
        this.handleConnectionError();
      }
    });

    // Handle connection errors
    this.eventSource.onerror = (error) => {
      console.error('EventSource error:', error);

      if (this.eventSource.readyState === EventSource.CLOSED) {
        this.handleConnectionError();
      }
    };

    // Handle successful connection
    this.eventSource.onopen = () => {
      console.log('Stream connected successfully');
      this.retryCount = 0;
    };
  }

  /**
   * Handle connection errors with retry logic
   */
  handleConnectionError() {
    if (this.isManuallyDisconnected) {
      return; // Don't retry if manually disconnected
    }

    if (this.retryCount < this.maxRetries) {
      this.retryCount++;
      console.log(`Connection lost. Retrying... (${this.retryCount}/${this.maxRetries})`);

      // Close existing connection
      if (this.eventSource) {
        this.eventSource.close();
        this.eventSource = null;
      }

      // Retry after delay
      setTimeout(() => {
        if (!this.isManuallyDisconnected) {
          this.connect();
        }
      }, this.retryDelay);
    } else {
      console.error('Max reconnection attempts reached');

      if (this.onError) {
        this.onError(new Error('Connection lost. Maximum retry attempts reached.'));
      }

      this.disconnect();
    }
  }

  /**
   * Manually disconnect from the stream
   */
  disconnect() {
    this.isManuallyDisconnected = true;

    if (this.eventSource) {
      console.log('Disconnecting from stream');
      this.eventSource.close();
      this.eventSource = null;
    }
  }

  /**
   * Check if stream is connected
   */
  isConnected() {
    return this.eventSource !== null && this.eventSource.readyState === EventSource.OPEN;
  }
}
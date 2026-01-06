/**
 * Session Page
 * Display live conversation with streaming messages
 */

import { SessionStream } from '../api/stream.js';
import { getSessionMessages } from '../api/client.js';
import { sessionState } from '../state/SessionState.js';
import { createMessageBubble } from '../components/MessageBubble.js';
import { createConnectionStatus } from '../components/ConnectionStatus.js';
import { createElement, clearElement, scrollToBottom, isScrolledToBottom } from '../utils/dom.js';

let stream = null;
let messagesContainer = null;
let shouldAutoScroll = true;

export async function renderSessionPage(sessionId) {
  const app = document.getElementById('app');
  clearElement(app);

  // Initialize session state
  sessionState.reset();
  sessionState.setSessionId(sessionId);

  // Create main container
  const container = createElement('div', ['flex', 'flex-col', 'h-screen', 'bg-gray-50']);

  // Header
  const header = createHeader(sessionId);
  container.appendChild(header);

  // Messages container
  messagesContainer = createElement('div', [
    'flex-1',
    'overflow-y-auto',
    'px-4',
    'py-6',
    'space-y-4',
  ]);
  messagesContainer.id = 'messages-container';

  // Listen for scroll to disable auto-scroll if user scrolls up
  messagesContainer.addEventListener('scroll', () => {
    shouldAutoScroll = isScrolledToBottom(messagesContainer);
  });

  container.appendChild(messagesContainer);

  // Footer
  const footer = createElement('div', [
    'border-t',
    'border-gray-200',
    'bg-white',
    'px-4',
    'py-3',
    'flex',
    'items-center',
    'justify-between',
  ]);

  const statusContainer = createElement('div', []);
  statusContainer.id = 'status-container';
  footer.appendChild(statusContainer);

  const backButton = document.createElement('button');
  backButton.className = 'btn-secondary text-sm px-4 py-2';
  backButton.textContent = '← Back to Home';
  backButton.onclick = () => {
    if (stream) {
      stream.disconnect();
    }
    window.location.hash = '#/';
  };
  footer.appendChild(backButton);

  container.appendChild(footer);

  app.appendChild(container);

  // Subscribe to state changes
  sessionState.subscribe(handleStateChange);

  // Start streaming
  startStreaming(sessionId);
}

function createHeader(sessionId) {
  const header = createElement('div', [
    'bg-white',
    'border-b',
    'border-gray-200',
    'px-4',
    'py-4',
    'shadow-sm',
  ]);

  const headerContent = createElement('div', [
    'max-w-7xl',
    'mx-auto',
    'flex',
    'items-center',
    'justify-between',
  ]);

  const title = createElement('h1', [
    'text-2xl',
    'font-bold',
    'text-gray-900',
  ], 'Council Session');

  const sessionInfo = createElement('div', [
    'text-sm',
    'text-gray-500',
  ], `ID: ${sessionId.slice(0, 8)}...`);

  const titleContainer = createElement('div', []);
  titleContainer.appendChild(title);
  titleContainer.appendChild(sessionInfo);

  headerContent.appendChild(titleContainer);

  header.appendChild(headerContent);

  return header;
}

function startStreaming(sessionId) {
  // Set connecting status
  sessionState.setStatus('connecting');

  // Create new stream
  stream = new SessionStream(sessionId);

  stream.onMessage = (message) => {
    sessionState.addMessage(message);
  };

  stream.onComplete = (data) => {
    console.log('Session completed:', data);
    sessionState.setStatus('completed');
  };

  stream.onError = (error) => {
    console.error('Stream error:', error);
    sessionState.setError(error.message);
  };

  // Connect to stream
  stream.connect();

  // Update status to connected once first message arrives
  const unsubscribe = sessionState.subscribe((state) => {
    if (state.messages.length > 0 && state.status === 'connecting') {
      sessionState.setStatus('connected');
      unsubscribe();
    }
  });
}

function handleStateChange(state) {
  // Update messages
  renderMessages(state.messages);

  // Update status
  updateStatus(state.status, state.error);

  // Auto-scroll to bottom if enabled
  if (shouldAutoScroll && messagesContainer) {
    scrollToBottom(messagesContainer);
  }
}

function renderMessages(messages) {
  if (!messagesContainer) return;

  // Clear existing messages
  clearElement(messagesContainer);

  // Render each message
  messages.forEach(message => {
    const bubble = createMessageBubble(message);
    messagesContainer.appendChild(bubble);
  });

  // Show empty state if no messages
  if (messages.length === 0) {
    const emptyState = createElement('div', [
      'text-center',
      'text-gray-500',
      'py-12',
    ]);

    const icon = createElement('div', [
      'text-6xl',
      'mb-4',
    ], '💬');

    const text = createElement('p', [
      'text-lg',
    ], 'Waiting for council to start...');

    emptyState.appendChild(icon);
    emptyState.appendChild(text);
    messagesContainer.appendChild(emptyState);
  }
}

function updateStatus(status, error) {
  const statusContainer = document.getElementById('status-container');
  if (!statusContainer) return;

  clearElement(statusContainer);

  const statusElement = createConnectionStatus(status, error);
  statusContainer.appendChild(statusElement);
}

// Cleanup on page leave
export function cleanupSessionPage() {
  if (stream) {
    stream.disconnect();
    stream = null;
  }
  shouldAutoScroll = true;
  messagesContainer = null;
}
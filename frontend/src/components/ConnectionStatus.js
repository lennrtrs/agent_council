/**
 * Connection Status Component
 * Displays current connection/session status
 */

import { createElement } from '../utils/dom.js';
import { getStatusText, getStatusColor } from '../utils/format.js';

export function createConnectionStatus(status, error = null) {
  const container = createElement('div', [
    'connection-status',
    'flex',
    'items-center',
    'gap-2',
    'px-4',
    'py-2',
    'rounded-full',
    'text-sm',
    'font-medium',
    'transition-all',
    status === 'error' ? 'bg-red-100' : 'bg-gray-100',
  ]);

  // Status indicator (animated dot)
  const dot = createElement('div', [
    'w-2',
    'h-2',
    'rounded-full',
    status === 'connecting' || status === 'connected' ? 'animate-pulse' : '',
    getStatusColor(status).replace('text-', 'bg-'),
  ]);

  container.appendChild(dot);

  // Status text
  const text = createElement('span', [
    getStatusColor(status),
  ], error ? `Error: ${error}` : getStatusText(status));

  container.appendChild(text);

  return container;
}

/**
 * Create a typing indicator for when agents are thinking
 */
export function createTypingIndicator(speakerName) {
  const container = createElement('div', [
    'typing-indicator',
    'flex',
    'items-center',
    'gap-2',
    'text-gray-500',
    'text-sm',
    'italic',
    'py-2',
    'animate-fade-in',
  ]);

  const text = createElement('span', [], `${speakerName} is thinking`);
  container.appendChild(text);

  // Animated dots
  const dots = createElement('div', ['flex', 'gap-1']);

  for (let i = 0; i < 3; i++) {
    const dot = createElement('div', [
      'w-1.5',
      'h-1.5',
      'bg-gray-400',
      'rounded-full',
      'animate-pulse',
    ]);
    dot.style.animationDelay = `${i * 0.2}s`;
    dots.appendChild(dot);
  }

  container.appendChild(dots);

  return container;
}
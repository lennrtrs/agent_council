/**
 * Formatting utility functions
 */

/**
 * Format timestamp to readable time
 */
export function formatTime(timestamp) {
  const date = new Date(timestamp);
  return date.toLocaleTimeString('en-US', {
    hour: '2-digit',
    minute: '2-digit',
  });
}

/**
 * Format timestamp to readable date and time
 */
export function formatDateTime(timestamp) {
  const date = new Date(timestamp);
  return date.toLocaleString('en-US', {
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  });
}

/**
 * Truncate text to max length
 */
export function truncate(text, maxLength = 100) {
  if (text.length <= maxLength) {
    return text;
  }
  return text.slice(0, maxLength) + '...';
}

/**
 * Get status display text
 */
export function getStatusText(status) {
  const statusTexts = {
    idle: 'Ready',
    connecting: 'Connecting to council...',
    connected: 'Live conversation',
    completed: 'Session completed',
    error: 'Connection error',
  };

  return statusTexts[status] || status;
}

/**
 * Get status color class
 */
export function getStatusColor(status) {
  const statusColors = {
    idle: 'text-gray-500',
    connecting: 'text-yellow-500',
    connected: 'text-green-500',
    completed: 'text-blue-500',
    error: 'text-red-500',
  };

  return statusColors[status] || 'text-gray-500';
}
/**
 * DOM utility functions
 */

/**
 * Create an element with classes and optional content
 */
export function createElement(tag, classes = [], content = '') {
  const element = document.createElement(tag);

  if (classes.length > 0) {
    element.className = classes.join(' ');
  }

  if (content) {
    if (typeof content === 'string') {
      element.textContent = content;
    } else if (content instanceof HTMLElement) {
      element.appendChild(content);
    }
  }

  return element;
}

/**
 * Clear all children from an element
 */
export function clearElement(element) {
  while (element.firstChild) {
    element.removeChild(element.firstChild);
  }
}

/**
 * Scroll element to bottom smoothly
 */
export function scrollToBottom(element, smooth = true) {
  element.scrollTo({
    top: element.scrollHeight,
    behavior: smooth ? 'smooth' : 'auto',
  });
}

/**
 * Check if element is scrolled to bottom
 */
export function isScrolledToBottom(element, threshold = 50) {
  const scrollTop = element.scrollTop;
  const scrollHeight = element.scrollHeight;
  const clientHeight = element.clientHeight;

  return scrollHeight - scrollTop - clientHeight < threshold;
}

/**
 * Show/hide element
 */
export function toggleVisibility(element, show) {
  if (show) {
    element.classList.remove('hidden');
  } else {
    element.classList.add('hidden');
  }
}

/**
 * Add event listener with automatic cleanup
 * Returns cleanup function
 */
export function addListener(element, event, handler) {
  element.addEventListener(event, handler);

  return () => {
    element.removeEventListener(event, handler);
  };
}
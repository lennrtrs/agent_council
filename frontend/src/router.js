/**
 * Simple Hash-based Router
 * Handles client-side navigation
 */

import { renderHomePage } from './pages/home.js';
import { renderSessionPage, cleanupSessionPage } from './pages/session.js';

let currentCleanup = null;

const routes = {
  '/': {
    render: renderHomePage,
    cleanup: null,
  },
  '/session/:id': {
    render: renderSessionPage,
    cleanup: cleanupSessionPage,
  },
};

/**
 * Parse route pattern and extract parameters
 */
function matchRoute(pattern, path) {
  const patternParts = pattern.split('/');
  const pathParts = path.split('/');

  if (patternParts.length !== pathParts.length) {
    return null;
  }

  const params = {};

  for (let i = 0; i < patternParts.length; i++) {
    const patternPart = patternParts[i];
    const pathPart = pathParts[i];

    if (patternPart.startsWith(':')) {
      // Parameter
      const paramName = patternPart.slice(1);
      params[paramName] = pathPart;
    } else if (patternPart !== pathPart) {
      // Mismatch
      return null;
    }
  }

  return params;
}

/**
 * Route to a specific path
 */
export async function route(path) {
  // Call cleanup function for previous route
  if (currentCleanup) {
    currentCleanup();
    currentCleanup = null;
  }

  // Find matching route
  for (const [pattern, config] of Object.entries(routes)) {
    const params = matchRoute(pattern, path);

    if (params !== null) {
      // Found matching route
      console.log('Routing to:', pattern, 'with params:', params);

      try {
        // Render the page
        if (Object.keys(params).length > 0) {
          // Route has parameters
          await config.render(...Object.values(params));
        } else {
          // Route has no parameters
          await config.render();
        }

        // Store cleanup function
        currentCleanup = config.cleanup;
      } catch (error) {
        console.error('Error rendering page:', error);
        showErrorPage(error.message);
      }

      return;
    }
  }

  // No route matched - 404
  console.warn('No route matched for:', path);
  show404Page();
}

/**
 * Get current path from hash
 */
function getPath() {
  const hash = window.location.hash.slice(1); // Remove #
  return hash || '/';
}

/**
 * Initialize router
 */
export function initRouter() {
  // Handle hash changes
  window.addEventListener('hashchange', () => {
    const path = getPath();
    route(path);
  });

  // Handle initial load
  const path = getPath();
  route(path);
}

/**
 * Navigate to a path
 */
export function navigate(path) {
  window.location.hash = `#${path}`;
}

/**
 * Show 404 page
 */
function show404Page() {
  const app = document.getElementById('app');
  app.innerHTML = `
    <div class="container-main text-center">
      <div class="py-16">
        <h1 class="text-6xl font-bold text-gray-900 mb-4">404</h1>
        <p class="text-xl text-gray-600 mb-8">Page not found</p>
        <button onclick="window.location.hash='#/'" class="btn-primary">
          Go to Home
        </button>
      </div>
    </div>
  `;
}

/**
 * Show error page
 */
function showErrorPage(message) {
  const app = document.getElementById('app');
  app.innerHTML = `
    <div class="container-main text-center">
      <div class="py-16">
        <h1 class="text-4xl font-bold text-red-600 mb-4">Error</h1>
        <p class="text-lg text-gray-700 mb-8">${message}</p>
        <button onclick="window.location.hash='#/'" class="btn-primary">
          Go to Home
        </button>
      </div>
    </div>
  `;
}
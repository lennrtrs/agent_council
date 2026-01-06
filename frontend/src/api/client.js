/**
 * API Client for Agent Council Backend
 */

const API_BASE_URL = '/api/v1';

/**
 * Generic fetch wrapper with error handling
 */
async function apiFetch(endpoint, options = {}) {
  const url = `${API_BASE_URL}${endpoint}`;

  try {
    const response = await fetch(url, {
      headers: {
        'Content-Type': 'application/json',
        ...options.headers,
      },
      ...options,
    });

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: response.statusText }));
      throw new Error(error.detail || `HTTP ${response.status}`);
    }

    return await response.json();
  } catch (error) {
    console.error(`API Error [${endpoint}]:`, error);
    throw error;
  }
}

/**
 * Get all available councils
 * @returns {Promise<Array>}
 */
export async function getCouncils() {
  const response = await apiFetch('/councils');
  return response.councils || [];
}

/**
 * Get council details by ID
 * @param {string} councilId
 * @returns {Promise<Object>}
 */
export async function getCouncil(councilId) {
  return apiFetch(`/councils/${councilId}`);
}

/**
 * Get all available moderators
 * @returns {Promise<Array>}
 */
export async function getModerators() {
  const response = await apiFetch('/moderators');
  return response.moderators || [];
}

/**
 * Get moderator details by ID
 * @param {string} moderatorId
 * @returns {Promise<Object>}
 */
export async function getModerator(moderatorId) {
  return apiFetch(`/moderators/${moderatorId}`);
}

/**
 * Create a new session
 * @param {Object} data - Session creation data
 * @param {string} data.council_id - Council ID
 * @param {string} data.moderator_id - Moderator ID
 * @param {string} data.user_question - User's question
 * @param {Object} data.config - Optional session config
 * @returns {Promise<Object>}
 */
export async function createSession(data) {
  return apiFetch('/sessions', {
    method: 'POST',
    body: JSON.stringify(data),
  });
}

/**
 * Get messages for a session (for completed sessions)
 * @param {string} sessionId
 * @returns {Promise<Array>}
 */
export async function getSessionMessages(sessionId) {
  return apiFetch(`/sessions/${sessionId}/messages`);
}

/**
 * Delete/terminate a session
 * @param {string} sessionId
 * @returns {Promise<void>}
 */
export async function deleteSession(sessionId) {
  return apiFetch(`/sessions/${sessionId}`, {
    method: 'DELETE',
  });
}
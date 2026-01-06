/**
 * Home Page
 * Council and moderator selection with question input
 */

import { getCouncils, getModerators, createSession } from '../api/client.js';
import { createCouncilCard } from '../components/CouncilCard.js';
import { createModeratorCard } from '../components/ModeratorCard.js';
import { createElement, clearElement } from '../utils/dom.js';

let selectedCouncilId = null;
let selectedModeratorId = null;
let councils = [];
let moderators = [];

export async function renderHomePage() {
  const app = document.getElementById('app');
  clearElement(app);

  // Create main container
  const container = createElement('div', ['container-main']);

  // Header
  const header = createElement('header', ['mb-12']);
  const title = createElement('h1', ['page-title'], 'Agent Council');
  const subtitle = createElement('p', ['page-subtitle'], 'Get wisdom from AI-powered advisory councils');

  header.appendChild(title);
  header.appendChild(subtitle);
  container.appendChild(header);

  // Council selection section
  const councilSection = createElement('section', ['mb-12']);
  const councilTitle = createElement('h2', ['section-title'], 'Select Your Council');
  councilSection.appendChild(councilTitle);

  const councilGrid = createElement('div', [
    'council-grid',
    'grid',
    'grid-cols-1',
    'md:grid-cols-2',
    'lg:grid-cols-3',
    'gap-6',
    'mb-8',
  ]);
  councilGrid.id = 'council-grid';
  councilSection.appendChild(councilGrid);

  container.appendChild(councilSection);

  // Moderator selection section
  const moderatorSection = createElement('section', ['mb-12']);
  const moderatorTitle = createElement('h2', ['section-title'], 'Select Your Moderator');
  moderatorSection.appendChild(moderatorTitle);

  const moderatorGrid = createElement('div', [
    'moderator-grid',
    'grid',
    'grid-cols-2',
    'md:grid-cols-3',
    'lg:grid-cols-4',
    'gap-4',
    'mb-8',
  ]);
  moderatorGrid.id = 'moderator-grid';
  moderatorSection.appendChild(moderatorGrid);

  container.appendChild(moderatorSection);

  // Question input section
  const questionSection = createElement('section', ['mb-8']);
  const questionTitle = createElement('h2', ['section-title'], 'Your Question');
  questionSection.appendChild(questionTitle);

  const questionCard = createElement('div', ['card', 'max-w-3xl', 'mx-auto']);

  const textarea = document.createElement('textarea');
  textarea.id = 'question-input';
  textarea.className = 'input resize-none';
  textarea.rows = 4;
  textarea.placeholder = 'What decision or problem would you like the council to discuss?';
  textarea.required = true;

  const charCount = createElement('div', [
    'text-sm',
    'text-gray-500',
    'mt-2',
    'text-right',
  ], '0 / 2000');
  charCount.id = 'char-count';

  textarea.addEventListener('input', () => {
    const length = textarea.value.length;
    charCount.textContent = `${length} / 2000`;
    charCount.className = length > 2000
      ? 'text-sm text-red-500 mt-2 text-right'
      : 'text-sm text-gray-500 mt-2 text-right';
  });

  questionCard.appendChild(textarea);
  questionCard.appendChild(charCount);
  questionSection.appendChild(questionCard);

  container.appendChild(questionSection);

  // Submit button
  const buttonContainer = createElement('div', ['text-center']);
  const submitButton = document.createElement('button');
  submitButton.id = 'submit-button';
  submitButton.className = 'btn-primary btn-disabled';
  submitButton.textContent = 'Start Council Session';
  submitButton.disabled = true;
  submitButton.onclick = handleSubmit;

  buttonContainer.appendChild(submitButton);
  container.appendChild(buttonContainer);

  // Error message container
  const errorContainer = createElement('div', [
    'hidden',
    'max-w-2xl',
    'mx-auto',
    'mt-6',
    'p-4',
    'bg-red-100',
    'border',
    'border-red-400',
    'text-red-700',
    'rounded-lg',
  ]);
  errorContainer.id = 'error-message';
  container.appendChild(errorContainer);

  // Loading indicator
  const loadingContainer = createElement('div', [
    'hidden',
    'fixed',
    'inset-0',
    'bg-black',
    'bg-opacity-50',
    'flex',
    'items-center',
    'justify-center',
    'z-50',
  ]);
  loadingContainer.id = 'loading';

  const spinner = createElement('div', ['spinner']);
  loadingContainer.appendChild(spinner);
  container.appendChild(loadingContainer);

  app.appendChild(container);

  // Load data
  await loadCouncilsAndModerators();

  // Setup validation
  setupValidation();
}

async function loadCouncilsAndModerators() {
  try {
    // Load councils and moderators in parallel
    [councils, moderators] = await Promise.all([
      getCouncils(),
      getModerators(),
    ]);

    renderCouncils();
    renderModerators();
  } catch (error) {
    console.error('Error loading data:', error);
    showError('Failed to load councils and moderators. Please refresh the page.');
  }
}

function renderCouncils() {
  const grid = document.getElementById('council-grid');
  clearElement(grid);

  councils.forEach(council => {
    const card = createCouncilCard(
      council,
      selectedCouncilId === council.council_id,
      selectCouncil
    );
    grid.appendChild(card);
  });
}

function renderModerators() {
  const grid = document.getElementById('moderator-grid');
  clearElement(grid);

  moderators.forEach(moderator => {
    const card = createModeratorCard(
      moderator,
      selectedModeratorId === moderator.moderator_id,
      selectModerator
    );
    grid.appendChild(card);
  });
}

function selectCouncil(councilId) {
  selectedCouncilId = councilId;
  renderCouncils();
  updateSubmitButton();
}

function selectModerator(moderatorId) {
  selectedModeratorId = moderatorId;
  renderModerators();
  updateSubmitButton();
}

function setupValidation() {
  const textarea = document.getElementById('question-input');
  textarea.addEventListener('input', updateSubmitButton);
}

function updateSubmitButton() {
  const textarea = document.getElementById('question-input');
  const button = document.getElementById('submit-button');
  const question = textarea.value.trim();

  const isValid =
    selectedCouncilId &&
    selectedModeratorId &&
    question.length >= 10 &&
    question.length <= 2000;

  button.disabled = !isValid;
  button.className = isValid ? 'btn-primary' : 'btn-primary btn-disabled';
}

async function handleSubmit() {
  const textarea = document.getElementById('question-input');
  const question = textarea.value.trim();

  if (!selectedCouncilId || !selectedModeratorId || !question) {
    showError('Please select a council, moderator, and enter your question.');
    return;
  }

  hideError();
  showLoading(true);

  try {
    const response = await createSession({
      council_id: selectedCouncilId,
      moderator_id: selectedModeratorId,
      user_question: question,
    });

    // Navigate to session page
    window.location.hash = `#/session/${response.session_id}`;
  } catch (error) {
    console.error('Error creating session:', error);
    showError(error.message || 'Failed to create session. Please try again.');
    showLoading(false);
  }
}

function showError(message) {
  const errorContainer = document.getElementById('error-message');
  errorContainer.textContent = message;
  errorContainer.classList.remove('hidden');

  // Auto-hide after 5 seconds
  setTimeout(() => {
    hideError();
  }, 5000);
}

function hideError() {
  const errorContainer = document.getElementById('error-message');
  errorContainer.classList.add('hidden');
}

function showLoading(show) {
  const loadingContainer = document.getElementById('loading');
  if (show) {
    loadingContainer.classList.remove('hidden');
  } else {
    loadingContainer.classList.add('hidden');
  }
}
/**
 * Council Card Component
 * Displays a council with its members
 */

import { createElement } from '../utils/dom.js';

export function createCouncilCard(council, isSelected, onSelect) {
  const card = createElement('div', [
    'council-card',
    'bg-white',
    'rounded-lg',
    'shadow-md',
    'p-6',
    'cursor-pointer',
    'transition-all',
    'hover:shadow-lg',
    'hover:scale-105',
    isSelected ? 'ring-4 ring-primary' : '',
  ]);

  card.onclick = () => onSelect(council.council_id);

  // Council image/icon
  const iconContainer = createElement('div', [
    'w-16',
    'h-16',
    'mx-auto',
    'mb-4',
    'bg-primary',
    'rounded-full',
    'flex',
    'items-center',
    'justify-center',
    'text-white',
    'text-2xl',
    'font-bold',
  ]);
  iconContainer.textContent = council.name.charAt(0);
  card.appendChild(iconContainer);

  // Council name
  const name = createElement('h3', [
    'text-xl',
    'font-bold',
    'text-gray-900',
    'mb-2',
    'text-center',
  ], council.name);
  card.appendChild(name);

  // Council description
  const description = createElement('p', [
    'text-gray-600',
    'text-sm',
    'mb-4',
    'text-center',
    'line-clamp-2',
  ], council.description);
  card.appendChild(description);

  // Members count
  const membersCount = createElement('div', [
    'flex',
    'items-center',
    'justify-center',
    'text-gray-500',
    'text-sm',
  ]);
  membersCount.innerHTML = `
    <svg class="w-4 h-4 mr-1" fill="currentColor" viewBox="0 0 20 20">
      <path d="M9 6a3 3 0 11-6 0 3 3 0 016 0zM17 6a3 3 0 11-6 0 3 3 0 016 0zM12.93 17c.046-.327.07-.66.07-1a6.97 6.97 0 00-1.5-4.33A5 5 0 0119 16v1h-6.07zM6 11a5 5 0 015 5v1H1v-1a5 5 0 015-5z"/>
    </svg>
    ${council.members.length} members
  `;
  card.appendChild(membersCount);

  // Selected indicator
  if (isSelected) {
    const selectedBadge = createElement('div', [
      'mt-4',
      'text-center',
      'text-primary',
      'font-semibold',
      'text-sm',
    ], '✓ Selected');
    card.appendChild(selectedBadge);
  }

  return card;
}
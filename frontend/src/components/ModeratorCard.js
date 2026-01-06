/**
 * Moderator Card Component
 * Displays a moderator with their information
 */

import { createElement } from '../utils/dom.js';

export function createModeratorCard(moderator, isSelected, onSelect) {
  const card = createElement('div', [
    'moderator-card',
    'bg-white',
    'rounded-lg',
    'shadow-md',
    'p-4',
    'cursor-pointer',
    'transition-all',
    'hover:shadow-lg',
    'hover:scale-105',
    isSelected ? 'ring-4 ring-moderator' : '',
  ]);

  card.onclick = () => onSelect(moderator.moderator_id);

  // Moderator avatar/icon
  const avatar = createElement('div', [
    'w-12',
    'h-12',
    'mx-auto',
    'mb-3',
    'bg-moderator',
    'rounded-full',
    'flex',
    'items-center',
    'justify-center',
    'text-white',
    'text-lg',
    'font-bold',
  ]);
  avatar.textContent = moderator.name.split(' ').map(n => n[0]).join('');
  card.appendChild(avatar);

  // Moderator name
  const name = createElement('h4', [
    'text-lg',
    'font-semibold',
    'text-gray-900',
    'mb-1',
    'text-center',
  ], moderator.name);
  card.appendChild(name);

  // Style tag
  const style = createElement('div', [
    'text-xs',
    'text-gray-600',
    'text-center',
    'mb-2',
    'italic',
  ], moderator.style || 'Professional moderator');
  card.appendChild(style);

  // Selected indicator
  if (isSelected) {
    const selectedBadge = createElement('div', [
      'mt-2',
      'text-center',
      'text-moderator',
      'font-semibold',
      'text-sm',
    ], '✓ Selected');
    card.appendChild(selectedBadge);
  }

  return card;
}
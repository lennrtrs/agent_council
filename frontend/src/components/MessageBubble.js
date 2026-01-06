/**
 * Message Bubble Component
 * Displays a single message in the conversation
 */

import { createElement } from '../utils/dom.js';
import { formatTime } from '../utils/format.js';

export function createMessageBubble(message) {
  const isUser = message.source === 'user';
  const isModerator = message.source && message.source.toLowerCase().includes('moderator');

  const wrapper = createElement('div', [
    'message-bubble',
    'flex',
    'gap-3',
    'mb-4',
    'animate-fade-in',
    isUser ? 'flex-row-reverse' : '',
  ]);

  // Avatar
  const avatar = createElement('div', [
    'flex-shrink-0',
    'w-10',
    'h-10',
    'rounded-full',
    'flex',
    'items-center',
    'justify-center',
    'text-white',
    'font-semibold',
    'text-sm',
    isUser ? 'bg-blue-500' : isModerator ? 'bg-moderator' : 'bg-gray-500',
  ]);

  // Get initials from source
  const initials = message.source
    ? message.source.split('_').map(s => s[0].toUpperCase()).join('')
    : '?';
  avatar.textContent = initials;

  wrapper.appendChild(avatar);

  // Message content container
  const contentContainer = createElement('div', [
    'flex-1',
    'max-w-2xl',
  ]);

  // Message header (name + timestamp)
  const header = createElement('div', [
    'flex',
    'items-center',
    'gap-2',
    'mb-1',
    isUser ? 'flex-row-reverse' : '',
  ]);

  const senderName = createElement('span', [
    'font-semibold',
    'text-sm',
    isModerator ? 'text-moderator' : 'text-gray-900',
  ], message.source ? message.source.replace(/_/g, ' ') : 'Unknown');

  const timestamp = createElement('span', [
    'text-xs',
    'text-gray-500',
  ], formatTime(message.timestamp));

  header.appendChild(senderName);
  header.appendChild(timestamp);
  contentContainer.appendChild(header);

  // Message text
  const textBubble = createElement('div', [
    'rounded-lg',
    'px-4',
    'py-3',
    'shadow-sm',
    isUser
      ? 'bg-blue-500 text-white'
      : isModerator
      ? 'bg-moderator-light bg-opacity-20 text-gray-900 border border-moderator-light'
      : 'bg-gray-100 text-gray-900',
  ]);

  const text = createElement('p', [
    'text-sm',
    'leading-relaxed',
    'whitespace-pre-wrap',
  ], message.content);

  textBubble.appendChild(text);
  contentContainer.appendChild(textBubble);

  wrapper.appendChild(contentContainer);

  return wrapper;
}
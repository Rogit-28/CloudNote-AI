/**
 * Slash command definitions for the block editor.
 *
 * Each command maps to a block type that will be inserted when selected.
 */

export interface Command {
  id: string;
  label: string;
  description: string;
  icon: string;
  keywords: string[];
  blockType: string;
  blockDefaults?: Record<string, unknown>;
}

export const COMMANDS: Command[] = [
  {
    id: 'paragraph',
    label: 'Text',
    description: 'Plain paragraph text',
    icon: 'T',
    keywords: ['text', 'paragraph', 'plain'],
    blockType: 'paragraph',
  },
  {
    id: 'heading1',
    label: 'Heading 1',
    description: 'Large section heading',
    icon: 'H1',
    keywords: ['h1', 'heading', 'title', 'large'],
    blockType: 'heading1',
  },
  {
    id: 'heading2',
    label: 'Heading 2',
    description: 'Medium section heading',
    icon: 'H2',
    keywords: ['h2', 'heading', 'subtitle', 'medium'],
    blockType: 'heading2',
  },
  {
    id: 'heading3',
    label: 'Heading 3',
    description: 'Small section heading',
    icon: 'H3',
    keywords: ['h3', 'heading', 'small'],
    blockType: 'heading3',
  },
  {
    id: 'bullet',
    label: 'Bullet List',
    description: 'Unordered list item',
    icon: '•',
    keywords: ['bullet', 'list', 'unordered', 'ul'],
    blockType: 'bullet',
  },
  {
    id: 'numbered',
    label: 'Numbered List',
    description: 'Ordered list item',
    icon: '1.',
    keywords: ['numbered', 'ordered', 'list', 'ol', 'number'],
    blockType: 'numbered',
  },
  {
    id: 'todo',
    label: 'To-do',
    description: 'Checkbox task item',
    icon: '☐',
    keywords: ['todo', 'task', 'check', 'checkbox'],
    blockType: 'todo',
  },
  {
    id: 'code',
    label: 'Code Block',
    description: 'Monospace code with language selector',
    icon: '</>',
    keywords: ['code', 'snippet', 'monospace', 'pre'],
    blockType: 'code',
    blockDefaults: { language: 'plaintext' },
  },
  {
    id: 'quote',
    label: 'Quote',
    description: 'Blockquote with optional citation',
    icon: '❝',
    keywords: ['quote', 'blockquote', 'cite'],
    blockType: 'quote',
  },
  {
    id: 'divider',
    label: 'Divider',
    description: 'Horizontal rule / section break',
    icon: '—',
    keywords: ['divider', 'hr', 'rule', 'line', 'separator'],
    blockType: 'divider',
  },
  {
    id: 'image',
    label: 'Image',
    description: 'Embed image from URL',
    icon: '🖼',
    keywords: ['image', 'photo', 'picture', 'embed', 'url'],
    blockType: 'image',
  },
];

/**
 * Filter the command list by a search query.
 * Matches against label, description, and keywords (case-insensitive).
 */
export function filterCommands(query: string): Command[] {
  const q = query.toLowerCase().trim();
  if (!q) return COMMANDS;
  return COMMANDS.filter(
    (cmd) =>
      cmd.label.toLowerCase().includes(q) ||
      cmd.description.toLowerCase().includes(q) ||
      cmd.keywords.some((k) => k.includes(q))
  );
}

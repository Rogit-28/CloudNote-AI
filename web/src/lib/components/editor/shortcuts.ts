/**
 * Markdown shortcut handler for the block editor.
 *
 * When a Paragraph block's content matches one of the shortcut patterns at
 * the start of the line, the block's type is converted and its content is
 * cleared.
 *
 * Patterns handled:
 *   `# `   → Heading 1
 *   `## `  → Heading 2
 *   `### ` → Heading 3
 *   `- `   → Bullet list
 *   `* `   → Bullet list
 *   `1. `  → Numbered list
 *   `[] `  → To-do
 *   `> `   → Quote
 *   ` ``` ` → Code block
 *   `---`  → Divider
 */

import type * as Y from 'yjs';

interface ShortcutRule {
  pattern: RegExp;
  blockType: string;
  defaults?: Record<string, unknown>;
}

const RULES: ShortcutRule[] = [
  { pattern: /^### $/, blockType: 'heading3' },
  { pattern: /^## $/, blockType: 'heading2' },
  { pattern: /^# $/, blockType: 'heading1' },
  { pattern: /^[-*] $/, blockType: 'bullet' },
  { pattern: /^\d+\. $/, blockType: 'numbered' },
  { pattern: /^\[\] $/, blockType: 'todo', defaults: { checked: false } },
  { pattern: /^> $/, blockType: 'quote' },
  { pattern: /^```$/, blockType: 'code', defaults: { language: 'plaintext' } },
  { pattern: /^---$/, blockType: 'divider' },
];

/**
 * Attempt to match `text` against all shortcut rules.
 *
 * If a rule matches, mutate `block` to change its type and clear its content.
 * Returns `true` if a conversion happened (caller should skip the default
 * `oninput` handler), `false` otherwise.
 */
export function applyMarkdownShortcut(
  text: string,
  block: Y.Map<unknown>
): boolean {
  for (const rule of RULES) {
    if (rule.pattern.test(text)) {
      block.doc?.transact(() => {
        block.set('type', rule.blockType);
        block.set('content', '');
        if (rule.defaults) {
          Object.entries(rule.defaults).forEach(([k, v]) => block.set(k, v));
        }
      });
      return true;
    }
  }
  return false;
}

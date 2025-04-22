<script lang="ts">
  import type * as Y from 'yjs';
  import { applyMarkdownShortcut } from '../shortcuts';

  interface Props {
    block: Y.Map<unknown>;
    index: number;
    focused: boolean;
    onFocus: (index: number) => void;
    onChange: (index: number, content: string) => void;
    onKeyDown?: (e: KeyboardEvent, index: number) => void;
    onLinkTrigger?: (query: string, index: number, offset: number) => void;
  }

  let { block, index, focused, onFocus, onChange, onKeyDown, onLinkTrigger }: Props = $props();

  let contentEl: HTMLElement | null = $state(null);
  let content = $state((block.get('content') as string) ?? '');

  function handleInput(e: Event) {
    const el = e.target as HTMLElement;
    const text = el.textContent ?? '';
    // Check for markdown shortcuts.
    const converted = applyMarkdownShortcut(text, block);
    if (!converted) {
      content = text;
      onChange(index, text);
      block.set('content', text);
    }
    // Check for [[ link trigger.
    const sel = window.getSelection();
    if (sel && sel.rangeCount > 0) {
      const range = sel.getRangeAt(0);
      const offset = range.startOffset;
      const beforeCursor = text.slice(0, offset);
      const match = beforeCursor.match(/\[\[([^\]]*)$/);
      if (match) {
        onLinkTrigger?.(match[1], index, offset);
      }
    }
  }

  function handleKeyDown(e: KeyboardEvent) {
    onKeyDown?.(e, index);
  }
</script>

<div
  bind:this={contentEl}
  class="paragraph"
  class:focused
  contenteditable="true"
  suppressContentEditableWarning
  role="textbox"
  aria-multiline="true"
  data-placeholder="Type '/' for commands…"
  onfocus={() => onFocus(index)}
  oninput={handleInput}
  onkeydown={handleKeyDown}
>{content}</div>

<style>
  .paragraph {
    min-height: 1.5rem;
    padding: 0.125rem 0;
    font-size: 1rem;
    line-height: 1.7;
    color: #111827;
    outline: none;
    caret-color: #6366f1;
  }

  .paragraph:empty::before {
    content: attr(data-placeholder);
    color: #9ca3af;
    pointer-events: none;
  }
</style>

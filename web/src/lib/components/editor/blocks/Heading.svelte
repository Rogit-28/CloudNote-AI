<script lang="ts">
  import type * as Y from 'yjs';

  interface Props {
    block: Y.Map<unknown>;
    index: number;
    focused: boolean;
    onFocus: (index: number) => void;
    onChange: (index: number, content: string) => void;
    onKeyDown?: (e: KeyboardEvent, index: number) => void;
  }

  let { block, index, focused, onFocus, onChange, onKeyDown }: Props = $props();

  let level = $derived(
    (block.get('type') as string) === 'heading1' ? 1 :
    (block.get('type') as string) === 'heading2' ? 2 : 3
  );
  let content = $state((block.get('content') as string) ?? '');

  function handleInput(e: Event) {
    const text = (e.target as HTMLElement).textContent ?? '';
    content = text;
    onChange(index, text);
    block.set('content', text);
  }

  function handleKeyDown(e: KeyboardEvent) {
    onKeyDown?.(e, index);
  }
</script>

{#if level === 1}
  <h1
    class="heading h1"
    class:focused
    contenteditable="true"
    suppressContentEditableWarning
    role="textbox"
    aria-multiline="true"
    data-placeholder="Heading 1"
    onfocus={() => onFocus(index)}
    oninput={handleInput}
    onkeydown={handleKeyDown}
  >{content}</h1>
{:else if level === 2}
  <h2
    class="heading h2"
    class:focused
    contenteditable="true"
    suppressContentEditableWarning
    role="textbox"
    aria-multiline="true"
    data-placeholder="Heading 2"
    onfocus={() => onFocus(index)}
    oninput={handleInput}
    onkeydown={handleKeyDown}
  >{content}</h2>
{:else}
  <h3
    class="heading h3"
    class:focused
    contenteditable="true"
    suppressContentEditableWarning
    role="textbox"
    aria-multiline="true"
    data-placeholder="Heading 3"
    onfocus={() => onFocus(index)}
    oninput={handleInput}
    onkeydown={handleKeyDown}
  >{content}</h3>
{/if}

<style>
  .heading {
    outline: none;
    font-weight: 700;
    line-height: 1.3;
    padding: 0.125rem 0;
    color: #111827;
    caret-color: #6366f1;
  }

  .heading:empty::before {
    content: attr(data-placeholder);
    color: #9ca3af;
    font-weight: 400;
    pointer-events: none;
  }

  .h1 { font-size: 1.875rem; }
  .h2 { font-size: 1.5rem; }
  .h3 { font-size: 1.25rem; }
</style>

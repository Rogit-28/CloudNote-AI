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

  let type = $derived((block.get('type') as string) ?? 'bullet');
  let content = $state((block.get('content') as string) ?? '');
  let checked = $state((block.get('checked') as boolean) ?? false);
  let listNumber = $derived((block.get('number') as number) ?? 1);

  function handleInput(e: Event) {
    const text = (e.target as HTMLElement).textContent ?? '';
    content = text;
    onChange(index, text);
    block.set('content', text);
  }

  function handleKeyDown(e: KeyboardEvent) {
    onKeyDown?.(e, index);
  }

  function toggleCheck() {
    checked = !checked;
    block.set('checked', checked);
  }
</script>

<div class="list-item" class:focused class:todo={type === 'todo'}>
  {#if type === 'bullet'}
    <span class="list-marker bullet">•</span>
  {:else if type === 'numbered'}
    <span class="list-marker numbered">{listNumber}.</span>
  {:else if type === 'todo'}
    <button
      class="todo-checkbox"
      class:checked
      onclick={toggleCheck}
      aria-label={checked ? 'Mark incomplete' : 'Mark complete'}
    >
      {#if checked}✓{/if}
    </button>
  {/if}
  <div
    class="list-content"
    class:todo-checked={type === 'todo' && checked}
    contenteditable="true"
    suppressContentEditableWarning
    role="textbox"
    aria-multiline="true"
    onfocus={() => onFocus(index)}
    oninput={handleInput}
    onkeydown={handleKeyDown}
  >{content}</div>
</div>

<style>
  .list-item {
    display: flex;
    align-items: flex-start;
    gap: 0.5rem;
    padding: 0.125rem 0;
  }

  .list-marker {
    flex-shrink: 0;
    font-size: 1rem;
    line-height: 1.7;
    color: #6b7280;
    user-select: none;
  }

  .numbered {
    min-width: 1.5rem;
    text-align: right;
  }

  .todo-checkbox {
    flex-shrink: 0;
    width: 1.125rem;
    height: 1.125rem;
    margin-top: 0.3rem;
    border: 2px solid #d1d5db;
    border-radius: 0.25rem;
    background: white;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 0.6875rem;
    color: white;
    transition: background 0.15s, border-color 0.15s;
  }

  .todo-checkbox.checked {
    background: #6366f1;
    border-color: #6366f1;
  }

  .list-content {
    flex: 1;
    min-height: 1.5rem;
    font-size: 1rem;
    line-height: 1.7;
    color: #111827;
    outline: none;
    caret-color: #6366f1;
  }

  .todo-checked {
    color: #9ca3af;
    text-decoration: line-through;
  }
</style>

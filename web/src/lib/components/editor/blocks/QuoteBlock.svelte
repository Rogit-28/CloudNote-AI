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

  let content = $state((block.get('content') as string) ?? '');
  let citation = $state((block.get('citation') as string) ?? '');

  function handleContentInput(e: Event) {
    const value = (e.target as HTMLElement).textContent ?? '';
    content = value;
    onChange(index, value);
    block.set('content', value);
  }

  function handleCitationInput(e: Event) {
    const value = (e.target as HTMLInputElement).value;
    citation = value;
    block.set('citation', value);
  }

  function handleKeyDown(e: KeyboardEvent) {
    onKeyDown?.(e, index);
  }
</script>

<blockquote class="quote-block" class:focused>
  <div
    class="quote-content"
    contenteditable="true"
    suppressContentEditableWarning
    onfocus={() => onFocus(index)}
    oninput={handleContentInput}
    onkeydown={handleKeyDown}
    role="textbox"
    aria-multiline="true"
  >{content}</div>
  <input
    class="quote-citation"
    type="text"
    placeholder="— Source (optional)"
    value={citation}
    oninput={handleCitationInput}
  />
</blockquote>

<style>
  .quote-block {
    border-left: 4px solid #6366f1;
    margin: 0.25rem 0;
    padding: 0.5rem 1rem;
    background: #f5f3ff;
    border-radius: 0 0.375rem 0.375rem 0;
  }

  .quote-block.focused {
    background: #ede9fe;
  }

  .quote-content {
    font-size: 1rem;
    line-height: 1.7;
    color: #374151;
    font-style: italic;
    outline: none;
    min-height: 1.5rem;
  }

  .quote-citation {
    margin-top: 0.375rem;
    font-size: 0.8125rem;
    color: #6b7280;
    background: transparent;
    border: none;
    outline: none;
    width: 100%;
    font-style: normal;
  }
</style>

<script lang="ts">
  import type * as Y from 'yjs';

  interface Props {
    block: Y.Map<unknown>;
    index: number;
    focused: boolean;
    onFocus: (index: number) => void;
    onChange: (index: number, content: string) => void;
  }

  let { block, index, focused, onFocus, onChange }: Props = $props();

  const LANGUAGES = [
    'plaintext', 'typescript', 'javascript', 'rust', 'python',
    'go', 'java', 'c', 'cpp', 'bash', 'sql', 'json', 'html', 'css', 'yaml',
  ];

  let content = $state((block.get('content') as string) ?? '');
  let language = $state((block.get('language') as string) ?? 'plaintext');

  function handleInput(e: Event) {
    const value = (e.target as HTMLTextAreaElement).value;
    content = value;
    onChange(index, value);
    block.set('content', value);
  }

  function handleLanguageChange(e: Event) {
    const value = (e.target as HTMLSelectElement).value;
    language = value;
    block.set('language', value);
  }

  function handleKeyDown(e: KeyboardEvent) {
    if (e.key === 'Tab') {
      e.preventDefault();
      const el = e.target as HTMLTextAreaElement;
      const start = el.selectionStart;
      const end = el.selectionEnd;
      const newValue = content.slice(0, start) + '  ' + content.slice(end);
      content = newValue;
      block.set('content', newValue);
      // Restore cursor after state update.
      requestAnimationFrame(() => {
        el.selectionStart = start + 2;
        el.selectionEnd = start + 2;
      });
    }
  }
</script>

<div class="code-block" class:focused>
  <div class="code-block-header">
    <span class="code-block-label">Code</span>
    <select
      class="language-selector"
      value={language}
      onchange={handleLanguageChange}
    >
      {#each LANGUAGES as lang}
        <option value={lang}>{lang}</option>
      {/each}
    </select>
  </div>
  <textarea
    class="code-content"
    value={content}
    spellcheck={false}
    autocomplete="off"
    autocorrect="off"
    autocapitalize="off"
    rows={Math.max(3, content.split('\n').length + 1)}
    onfocus={() => onFocus(index)}
    oninput={handleInput}
    onkeydown={handleKeyDown}
  ></textarea>
</div>

<style>
  .code-block {
    border: 1px solid #e5e7eb;
    border-radius: 0.5rem;
    overflow: hidden;
    margin: 0.25rem 0;
    background: #1e1e1e;
  }

  .code-block.focused {
    border-color: #6366f1;
    box-shadow: 0 0 0 2px rgba(99, 102, 241, 0.15);
  }

  .code-block-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0.375rem 0.75rem;
    background: #2d2d2d;
    border-bottom: 1px solid #3d3d3d;
  }

  .code-block-label {
    font-size: 0.75rem;
    font-weight: 600;
    color: #9ca3af;
    text-transform: uppercase;
    letter-spacing: 0.05em;
  }

  .language-selector {
    font-size: 0.75rem;
    padding: 0.125rem 0.5rem;
    background: #3d3d3d;
    color: #e5e7eb;
    border: 1px solid #4b5563;
    border-radius: 0.25rem;
    cursor: pointer;
  }

  .code-content {
    display: block;
    width: 100%;
    padding: 0.75rem 1rem;
    background: transparent;
    color: #e5e7eb;
    font-family: 'JetBrains Mono', 'Fira Code', 'Cascadia Code', monospace;
    font-size: 0.875rem;
    line-height: 1.6;
    border: none;
    outline: none;
    resize: none;
    tab-size: 2;
    white-space: pre;
    overflow-x: auto;
    box-sizing: border-box;
  }
</style>

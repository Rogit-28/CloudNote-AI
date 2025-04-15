<script lang="ts">
  let {
    content = '',
    focused = false,
    onupdate,
    onkeydown,
    onfocus,
    onchangetype,
  }: {
    content?: string;
    focused?: boolean;
    onupdate: (content: string) => void;
    onkeydown: (e: KeyboardEvent) => void;
    onfocus: () => void;
    onchangetype?: (type: string, meta?: Record<string, unknown>) => void;
  } = $props();

  let el: HTMLDivElement | undefined = $state();

  $effect(() => {
    if (focused && el) {
      el.focus();
    }
  });

  function handleInput() {
    if (el) {
      onupdate(el.textContent ?? '');
    }
  }

  function handleKeydown(e: KeyboardEvent) {
    // Markdown shortcuts: detect on space after prefix
    if (e.key === ' ' && el && onchangetype) {
      const text = el.textContent ?? '';
      if (text === '#') { onchangetype('heading', { level: 1 }); e.preventDefault(); return; }
      if (text === '##') { onchangetype('heading', { level: 2 }); e.preventDefault(); return; }
      if (text === '###') { onchangetype('heading', { level: 3 }); e.preventDefault(); return; }
      if (text === '-' || text === '*') { onchangetype('list', { listType: 'bullet' }); e.preventDefault(); return; }
      if (text === '1.') { onchangetype('list', { listType: 'numbered' }); e.preventDefault(); return; }
      if (text === '[]') { onchangetype('list', { listType: 'todo' }); e.preventDefault(); return; }
    }
    onkeydown(e);
  }
</script>

<div
  bind:this={el}
  class="paragraph"
  contenteditable="true"
  role="textbox"
  oninput={handleInput}
  onkeydown={handleKeydown}
  onfocus={onfocus}
  data-placeholder="Type '/' for commands..."
>{content}</div>

<style>
  .paragraph {
    padding: 4px 8px;
    min-height: 1.6em;
    outline: none;
    line-height: 1.6;
    word-break: break-word;
  }

  .paragraph:empty::before {
    content: attr(data-placeholder);
    color: var(--color-text-secondary, #999);
    pointer-events: none;
  }
</style>

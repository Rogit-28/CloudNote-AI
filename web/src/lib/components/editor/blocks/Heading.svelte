<script lang="ts">
  let {
    content = '',
    level = 1,
    focused = false,
    onupdate,
    onkeydown,
    onfocus,
  }: {
    content?: string;
    level?: number;
    focused?: boolean;
    onupdate: (content: string) => void;
    onkeydown: (e: KeyboardEvent) => void;
    onfocus: () => void;
  } = $props();

  let el: HTMLDivElement | undefined = $state();

  $effect(() => {
    if (focused && el) {
      el.focus();
    }
  });

  function handleInput() {
    if (el) onupdate(el.textContent ?? '');
  }

  const fontSize = $derived(
    level === 1 ? '2rem' :
    level === 2 ? '1.5rem' :
    level === 3 ? '1.25rem' :
    level === 4 ? '1.125rem' :
    level === 5 ? '1rem' : '0.875rem'
  );
</script>

<div
  bind:this={el}
  class="heading"
  contenteditable="true"
  role="heading"
  aria-level={level}
  oninput={handleInput}
  onkeydown={onkeydown}
  onfocus={onfocus}
  style:font-size={fontSize}
  data-placeholder={`Heading ${level}`}
>{content}</div>

<style>
  .heading {
    padding: 4px 8px;
    font-weight: 600;
    outline: none;
    line-height: 1.3;
    word-break: break-word;
  }

  .heading:empty::before {
    content: attr(data-placeholder);
    color: var(--color-text-secondary, #999);
    pointer-events: none;
  }
</style>

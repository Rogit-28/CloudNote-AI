<script lang="ts">
  let {
    content = '',
    listType = 'bullet',
    checked = false,
    focused = false,
    onupdate,
    onkeydown,
    onfocus,
  }: {
    content?: string;
    listType?: string;
    checked?: boolean;
    focused?: boolean;
    onupdate: (content: string) => void;
    onkeydown: (e: KeyboardEvent) => void;
    onfocus: () => void;
  } = $props();

  let el: HTMLDivElement | undefined = $state();
  let isChecked = $state(checked);

  $effect(() => {
    if (focused && el) {
      el.focus();
    }
  });

  function handleInput() {
    if (el) onupdate(el.textContent ?? '');
  }

  function toggleCheck() {
    isChecked = !isChecked;
  }

  const marker = $derived(
    listType === 'bullet' ? '•' :
    listType === 'numbered' ? '1.' : ''
  );
</script>

<div class="list-block" class:todo={listType === 'todo'}>
  {#if listType === 'todo'}
    <button class="checkbox" onclick={toggleCheck} aria-label="Toggle task">
      {#if isChecked}
        <span class="check">✓</span>
      {:else}
        <span class="unchecked" />
      {/if}
    </button>
  {:else}
    <span class="marker">{marker}</span>
  {/if}
  <div
    bind:this={el}
    class="list-content"
    class:checked={isChecked && listType === 'todo'}
    contenteditable="true"
    role="textbox"
    oninput={handleInput}
    onkeydown={onkeydown}
    onfocus={onfocus}
    data-placeholder="List item"
  >{content}</div>
</div>

<style>
  .list-block {
    display: flex;
    align-items: flex-start;
    gap: 8px;
    padding: 2px 8px;
  }

  .marker {
    min-width: 1.2em;
    text-align: center;
    color: var(--color-text-secondary, #999);
    line-height: 1.6;
    user-select: none;
  }

  .checkbox {
    width: 18px;
    height: 18px;
    margin-top: 3px;
    border: 2px solid var(--color-border, #ccc);
    border-radius: 3px;
    background: transparent;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    padding: 0;
    flex-shrink: 0;
  }

  .check {
    color: var(--color-primary, #3b82f6);
    font-size: 0.75rem;
    font-weight: 700;
  }

  .list-content {
    flex: 1;
    outline: none;
    line-height: 1.6;
    min-height: 1.6em;
    word-break: break-word;
  }

  .list-content.checked {
    text-decoration: line-through;
    color: var(--color-text-secondary, #999);
  }

  .list-content:empty::before {
    content: attr(data-placeholder);
    color: var(--color-text-secondary, #999);
    pointer-events: none;
  }
</style>

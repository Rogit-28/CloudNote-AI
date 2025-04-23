<script lang="ts">
  import { searchPages, insertPageLink, type PageRef } from './links';

  interface Props {
    workspaceId: string;
    query: string;
    position: { top: number; left: number };
    targetEl: HTMLElement | null;
    onClose: () => void;
  }

  let { workspaceId, query, position, targetEl, onClose }: Props = $props();

  let results = $state<PageRef[]>([]);
  let activeIndex = $state(0);
  let loading = $state(false);

  let abortController: AbortController | null = null;

  $effect(() => {
    if (!query.trim()) {
      results = [];
      return;
    }
    abortController?.abort();
    abortController = new AbortController();
    loading = true;
    searchPages(workspaceId, query, abortController.signal).then((pages) => {
      results = pages;
      activeIndex = 0;
      loading = false;
    });
  });

  function select(page: PageRef) {
    if (targetEl) {
      insertPageLink(targetEl, page);
    }
    onClose();
  }

  function handleKeyDown(e: KeyboardEvent) {
    if (e.key === 'ArrowDown') {
      e.preventDefault();
      activeIndex = (activeIndex + 1) % Math.max(results.length, 1);
    } else if (e.key === 'ArrowUp') {
      e.preventDefault();
      activeIndex = (activeIndex - 1 + Math.max(results.length, 1)) % Math.max(results.length, 1);
    } else if (e.key === 'Enter') {
      e.preventDefault();
      if (results[activeIndex]) select(results[activeIndex]);
    } else if (e.key === 'Escape') {
      e.preventDefault();
      onClose();
    }
  }
</script>

<svelte:window onkeydown={handleKeyDown} />

<div
  class="link-suggestion"
  style="top: {position.top}px; left: {position.left}px;"
  role="listbox"
  aria-label="Page link suggestions"
>
  {#if loading}
    <div class="link-suggestion-status">Searching…</div>
  {:else if results.length === 0}
    <div class="link-suggestion-status">No pages found</div>
  {:else}
    {#each results as page, i}
      <button
        class="link-suggestion-item"
        class:active={i === activeIndex}
        role="option"
        aria-selected={i === activeIndex}
        onclick={() => select(page)}
        onmouseenter={() => { activeIndex = i; }}
      >
        <span class="link-suggestion-icon">📄</span>
        <span class="link-suggestion-title">{page.title}</span>
      </button>
    {/each}
  {/if}
</div>

<style>
  .link-suggestion {
    position: fixed;
    z-index: 9999;
    background: white;
    border: 1px solid #e5e7eb;
    border-radius: 0.625rem;
    box-shadow: 0 8px 30px rgba(0, 0, 0, 0.12);
    min-width: 220px;
    max-height: 240px;
    overflow-y: auto;
    padding: 0.375rem;
  }

  .link-suggestion-status {
    padding: 0.625rem 1rem;
    font-size: 0.875rem;
    color: #9ca3af;
    text-align: center;
  }

  .link-suggestion-item {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    width: 100%;
    padding: 0.5rem 0.625rem;
    border: none;
    background: transparent;
    border-radius: 0.375rem;
    cursor: pointer;
    text-align: left;
    transition: background 0.1s;
  }

  .link-suggestion-item.active,
  .link-suggestion-item:hover {
    background: #f5f3ff;
  }

  .link-suggestion-icon {
    font-size: 0.875rem;
    flex-shrink: 0;
  }

  .link-suggestion-title {
    font-size: 0.875rem;
    color: #111827;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
</style>

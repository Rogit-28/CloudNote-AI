<script lang="ts">
  import { filterCommands, type Command } from './commands';

  interface Props {
    query: string;
    position: { top: number; left: number };
    onSelect: (command: Command) => void;
    onClose: () => void;
  }

  let { query, position, onSelect, onClose }: Props = $props();

  let activeIndex = $state(0);
  let commands = $derived(filterCommands(query));

  $effect(() => {
    // Reset selection when filtered list changes.
    activeIndex = 0;
  });

  function handleKeyDown(e: KeyboardEvent) {
    if (e.key === 'ArrowDown') {
      e.preventDefault();
      activeIndex = (activeIndex + 1) % Math.max(commands.length, 1);
    } else if (e.key === 'ArrowUp') {
      e.preventDefault();
      activeIndex = (activeIndex - 1 + Math.max(commands.length, 1)) % Math.max(commands.length, 1);
    } else if (e.key === 'Enter') {
      e.preventDefault();
      if (commands[activeIndex]) {
        onSelect(commands[activeIndex]);
      }
    } else if (e.key === 'Escape') {
      e.preventDefault();
      onClose();
    }
  }

  // Expose keydown handler so the parent can forward keyboard events.
  export { handleKeyDown };
</script>

<svelte:window onkeydown={handleKeyDown} />

<!-- svelte-ignore a11y_click_events_have_key_events -->
<div
  class="slash-menu"
  style="top: {position.top}px; left: {position.left}px;"
  role="listbox"
  aria-label="Block type menu"
>
  {#if commands.length === 0}
    <div class="slash-menu-empty">No commands found</div>
  {:else}
    {#each commands as cmd, i}
      <button
        class="slash-menu-item"
        class:active={i === activeIndex}
        role="option"
        aria-selected={i === activeIndex}
        onclick={() => onSelect(cmd)}
        onmouseenter={() => { activeIndex = i; }}
      >
        <span class="slash-menu-icon">{cmd.icon}</span>
        <span class="slash-menu-text">
          <span class="slash-menu-label">{cmd.label}</span>
          <span class="slash-menu-description">{cmd.description}</span>
        </span>
      </button>
    {/each}
  {/if}
</div>

<style>
  .slash-menu {
    position: fixed;
    z-index: 9999;
    background: white;
    border: 1px solid #e5e7eb;
    border-radius: 0.625rem;
    box-shadow: 0 8px 30px rgba(0, 0, 0, 0.12);
    min-width: 260px;
    max-height: 320px;
    overflow-y: auto;
    padding: 0.375rem;
  }

  .slash-menu-empty {
    padding: 0.75rem 1rem;
    font-size: 0.875rem;
    color: #9ca3af;
    text-align: center;
  }

  .slash-menu-item {
    display: flex;
    align-items: center;
    gap: 0.625rem;
    width: 100%;
    padding: 0.5rem 0.625rem;
    border: none;
    background: transparent;
    border-radius: 0.375rem;
    cursor: pointer;
    text-align: left;
    transition: background 0.1s;
  }

  .slash-menu-item.active,
  .slash-menu-item:hover {
    background: #f5f3ff;
  }

  .slash-menu-icon {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 2rem;
    height: 2rem;
    background: #f3f4f6;
    border-radius: 0.375rem;
    font-size: 0.8125rem;
    font-weight: 600;
    color: #374151;
    flex-shrink: 0;
  }

  .slash-menu-text {
    display: flex;
    flex-direction: column;
    gap: 0.0625rem;
  }

  .slash-menu-label {
    font-size: 0.875rem;
    font-weight: 500;
    color: #111827;
  }

  .slash-menu-description {
    font-size: 0.75rem;
    color: #9ca3af;
  }
</style>

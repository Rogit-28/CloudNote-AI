<script lang="ts">
  import * as Y from 'yjs';
  import Block from './Block.svelte';
  import SlashMenu from './SlashMenu.svelte';
  import DragHandle from './DragHandle.svelte';
  import type { Command } from './commands';
  import { editorStore } from '$lib/stores/editor';
  import { onDragStart, onDragOver, onDrop, clearDropIndicator } from './dnd';

  interface Props {
    blocks: Y.Array<Y.Map<unknown>>;
    readonly?: boolean;
  }

  let { blocks, readonly = false }: Props = $props();

  // Slash menu state.
  let slashMenuOpen = $state(false);
  let slashMenuQuery = $state('');
  let slashMenuPosition = $state({ top: 0, left: 0 });
  let slashTriggerIndex = $state(-1);

  // Drag-and-drop state.
  let draggingIndex = $state(-1);
  let dropTargetIndex = $state(-1);

  function handleFocus(index: number) {
    editorStore.setFocused(index);
  }

  function handleChange(index: number, content: string) {
    editorStore.updateBlock(index, { content });
  }

  function handleKeyDown(e: KeyboardEvent, index: number) {
    if (e.key === '/') {
      // Open slash menu at cursor position.
      const range = window.getSelection()?.getRangeAt(0);
      if (range) {
        const rect = range.getBoundingClientRect();
        slashMenuPosition = { top: rect.bottom + window.scrollY + 4, left: rect.left + window.scrollX };
      }
      slashMenuQuery = '';
      slashTriggerIndex = index;
      slashMenuOpen = true;
      return;
    }

    if (slashMenuOpen) {
      if (e.key === 'Backspace' && slashMenuQuery.length === 0) {
        slashMenuOpen = false;
        return;
      }
      if (e.key.length === 1 && !e.ctrlKey && !e.metaKey) {
        slashMenuQuery += e.key;
        e.preventDefault();
        return;
      }
      if (e.key === 'Backspace') {
        slashMenuQuery = slashMenuQuery.slice(0, -1);
        e.preventDefault();
        return;
      }
      return;
    }

    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      editorStore.addBlockAfter(index, blocks);
    }

    if (e.key === 'Backspace') {
      const block = blocks.get(index);
      const content = (block?.get('content') as string) ?? '';
      if (content === '' && blocks.length > 1) {
        e.preventDefault();
        editorStore.removeBlock(index, blocks);
      }
    }
  }

  function handleSlashSelect(command: Command) {
    slashMenuOpen = false;
    if (slashTriggerIndex < 0) return;
    editorStore.convertBlock(slashTriggerIndex, command.blockType, command.blockDefaults ?? {}, blocks);
  }

  function handleSlashClose() {
    slashMenuOpen = false;
  }

  function handleLinkTrigger(query: string, index: number, offset: number) {
    // Handled by LinkSuggestion inside Paragraph.
  }
</script>

<div class="block-editor" class:readonly>
  {#each { length: blocks.length } as _, i}
    {@const block = blocks.get(i)}
    {#if block}
      <div
        class="block-wrapper"
        class:drag-over={dropTargetIndex === i}
        draggable={!readonly}
        ondragstart={(e) => { draggingIndex = i; onDragStart(e, i); }}
        ondragover={(e) => { dropTargetIndex = i; onDragOver(e, i); }}
        ondrop={(e) => { onDrop(e, i, blocks); draggingIndex = -1; dropTargetIndex = -1; clearDropIndicator(); }}
        ondragleave={() => { dropTargetIndex = -1; }}
        ondragend={() => { draggingIndex = -1; dropTargetIndex = -1; clearDropIndicator(); }}
      >
        {#if !readonly}
          <DragHandle blockIndex={i} />
        {/if}
        <div class="block-content">
          <Block
            {block}
            index={i}
            focused={editorStore.focusedIndex === i}
            onFocus={handleFocus}
            onChange={handleChange}
            onKeyDown={handleKeyDown}
          />
        </div>
      </div>
    {/if}
  {/each}

  {#if blocks.length === 0}
    <button
      class="empty-hint"
      onclick={() => editorStore.addBlock(blocks)}
    >
      Click to start writing, or type '/' for commands…
    </button>
  {/if}
</div>

{#if slashMenuOpen}
  <SlashMenu
    query={slashMenuQuery}
    position={slashMenuPosition}
    onSelect={handleSlashSelect}
    onClose={handleSlashClose}
  />
{/if}

<style>
  .block-editor {
    padding: 1rem 0;
    min-height: 200px;
    position: relative;
  }

  .block-editor.readonly {
    pointer-events: none;
    opacity: 0.85;
  }

  .block-wrapper {
    display: flex;
    align-items: flex-start;
    gap: 0.25rem;
    position: relative;
    padding: 0.0625rem 0;
    border-radius: 0.25rem;
    transition: background 0.1s;
  }

  .block-wrapper.drag-over {
    border-top: 2px solid #6366f1;
    margin-top: -2px;
  }

  .block-content {
    flex: 1;
    min-width: 0;
  }

  .empty-hint {
    display: block;
    width: 100%;
    padding: 0.75rem 0;
    background: transparent;
    border: none;
    font-size: 1rem;
    color: #d1d5db;
    cursor: text;
    text-align: left;
  }
</style>

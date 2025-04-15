<script lang="ts">
  import Block from './Block.svelte';

  interface BlockData {
    id: string;
    type: string;
    content: string;
    meta?: Record<string, unknown>;
  }

  let { blocks = $bindable([]), onchange }: {
    blocks: BlockData[];
    onchange?: (blocks: BlockData[]) => void;
  } = $props();

  let focusedIndex: number | null = $state(null);

  function generateId(): string {
    return crypto.randomUUID();
  }

  function addBlock(index: number, type: string = 'paragraph') {
    const newBlock: BlockData = { id: generateId(), type, content: '' };
    blocks.splice(index + 1, 0, newBlock);
    blocks = [...blocks];
    focusedIndex = index + 1;
    onchange?.(blocks);
  }

  function deleteBlock(index: number) {
    if (blocks.length <= 1) return;
    blocks.splice(index, 1);
    blocks = [...blocks];
    focusedIndex = Math.max(0, index - 1);
    onchange?.(blocks);
  }

  function updateBlock(index: number, content: string) {
    blocks[index] = { ...blocks[index], content };
    blocks = [...blocks];
    onchange?.(blocks);
  }

  function changeType(index: number, newType: string, meta?: Record<string, unknown>) {
    blocks[index] = { ...blocks[index], type: newType, meta: { ...blocks[index].meta, ...meta } };
    blocks = [...blocks];
    onchange?.(blocks);
  }

  function handleKeydown(event: KeyboardEvent, index: number) {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault();
      addBlock(index);
    }
    if (event.key === 'Backspace' && blocks[index].content === '') {
      event.preventDefault();
      deleteBlock(index);
    }
    if (event.key === 'ArrowUp' && index > 0) {
      focusedIndex = index - 1;
    }
    if (event.key === 'ArrowDown' && index < blocks.length - 1) {
      focusedIndex = index + 1;
    }
  }

  // Ensure there is always at least one block.
  $effect(() => {
    if (blocks.length === 0) {
      blocks = [{ id: generateId(), type: 'paragraph', content: '' }];
    }
  });
</script>

<div class="block-editor" role="textbox" aria-multiline="true">
  {#each blocks as block, index (block.id)}
    <Block
      {block}
      focused={focusedIndex === index}
      onupdate={(content) => updateBlock(index, content)}
      onkeydown={(e) => handleKeydown(e, index)}
      onchangetype={(type, meta) => changeType(index, type, meta)}
      onfocus={() => { focusedIndex = index; }}
    />
  {/each}
</div>

<style>
  .block-editor {
    max-width: 720px;
    margin: 0 auto;
    padding: 1rem 0;
    min-height: 300px;
  }
</style>

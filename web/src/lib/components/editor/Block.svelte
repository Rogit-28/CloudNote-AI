<script lang="ts">
  import Paragraph from './blocks/Paragraph.svelte';
  import Heading from './blocks/Heading.svelte';
  import ListBlock from './blocks/ListBlock.svelte';

  interface BlockData {
    id: string;
    type: string;
    content: string;
    meta?: Record<string, unknown>;
  }

  let {
    block,
    focused = false,
    onupdate,
    onkeydown,
    onchangetype,
    onfocus,
  }: {
    block: BlockData;
    focused?: boolean;
    onupdate: (content: string) => void;
    onkeydown: (e: KeyboardEvent) => void;
    onchangetype: (type: string, meta?: Record<string, unknown>) => void;
    onfocus: () => void;
  } = $props();
</script>

<div
  class="block-wrapper"
  class:focused
  role="group"
>
  {#if block.type === 'paragraph'}
    <Paragraph
      content={block.content}
      {focused}
      {onupdate}
      {onkeydown}
      {onfocus}
      {onchangetype}
    />
  {:else if block.type === 'heading'}
    <Heading
      content={block.content}
      level={block.meta?.level as number ?? 1}
      {focused}
      {onupdate}
      {onkeydown}
      {onfocus}
    />
  {:else if block.type === 'list'}
    <ListBlock
      content={block.content}
      listType={block.meta?.listType as string ?? 'bullet'}
      checked={block.meta?.checked as boolean ?? false}
      {focused}
      {onupdate}
      {onkeydown}
      {onfocus}
    />
  {:else}
    <Paragraph
      content={block.content}
      {focused}
      {onupdate}
      {onkeydown}
      {onfocus}
      {onchangetype}
    />
  {/if}
</div>

<style>
  .block-wrapper {
    position: relative;
    padding: 2px 0;
    border-left: 2px solid transparent;
    transition: border-color 0.15s;
  }

  .block-wrapper.focused {
    border-left-color: var(--color-primary, #3b82f6);
  }
</style>

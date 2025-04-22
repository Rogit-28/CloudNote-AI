<script lang="ts">
  import type * as Y from 'yjs';
  import Paragraph from './blocks/Paragraph.svelte';
  import Heading from './blocks/Heading.svelte';
  import ListBlock from './blocks/ListBlock.svelte';
  import CodeBlock from './blocks/CodeBlock.svelte';
  import QuoteBlock from './blocks/QuoteBlock.svelte';
  import DividerBlock from './blocks/DividerBlock.svelte';
  import ImageBlock from './blocks/ImageBlock.svelte';

  interface Props {
    block: Y.Map<unknown>;
    index: number;
    focused: boolean;
    onFocus: (index: number) => void;
    onChange: (index: number, content: string) => void;
    onKeyDown?: (e: KeyboardEvent, index: number) => void;
  }

  let { block, index, focused, onFocus, onChange, onKeyDown }: Props = $props();

  let type = $derived((block.get('type') as string) ?? 'paragraph');
</script>

{#if type === 'paragraph'}
  <Paragraph {block} {index} {focused} {onFocus} {onChange} {onKeyDown} />
{:else if type === 'heading1' || type === 'heading2' || type === 'heading3'}
  <Heading {block} {index} {focused} {onFocus} {onChange} {onKeyDown} />
{:else if type === 'bullet' || type === 'numbered' || type === 'todo'}
  <ListBlock {block} {index} {focused} {onFocus} {onChange} {onKeyDown} />
{:else if type === 'code'}
  <CodeBlock {block} {index} {focused} {onFocus} {onChange} />
{:else if type === 'quote'}
  <QuoteBlock {block} {index} {focused} {onFocus} {onChange} {onKeyDown} />
{:else if type === 'divider'}
  <DividerBlock {block} {index} {onFocus} />
{:else if type === 'image'}
  <ImageBlock {block} {index} {focused} {onFocus} />
{/if}

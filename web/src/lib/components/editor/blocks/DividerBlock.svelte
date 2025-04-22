<script lang="ts">
  import type * as Y from 'yjs';

  interface Props {
    block: Y.Map<unknown>;
    index: number;
    onFocus: (index: number) => void;
  }

  let { block, index, onFocus }: Props = $props();
</script>

<div
  class="divider-block"
  role="separator"
  tabindex="0"
  onfocus={() => onFocus(index)}
  onclick={() => onFocus(index)}
>
  <hr class="divider-line" />
</div>

<style>
  .divider-block {
    padding: 0.5rem 0;
    cursor: default;
    outline: none;
  }

  .divider-block:focus .divider-line {
    border-color: #6366f1;
  }

  .divider-line {
    border: none;
    border-top: 2px solid #e5e7eb;
    margin: 0;
    border-radius: 1px;
    transition: border-color 0.15s;
  }
</style>

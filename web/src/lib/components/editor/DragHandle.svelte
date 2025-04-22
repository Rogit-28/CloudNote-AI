<script lang="ts">
  interface Props {
    blockIndex: number;
  }

  let { blockIndex }: Props = $props();

  let visible = $state(false);

  function handleMouseEnter() {
    visible = true;
  }

  function handleMouseLeave() {
    visible = false;
  }
</script>

<!-- The drag handle lives inside the block-wrapper's flex layout.
     Hovering anywhere on the wrapper reveals it via CSS. -->
<div
  class="drag-handle"
  class:visible
  aria-label="Drag to reorder block"
  title="Drag to reorder"
  onmouseenter={handleMouseEnter}
  onmouseleave={handleMouseLeave}
>
  <svg width="10" height="16" viewBox="0 0 10 16" fill="currentColor" aria-hidden="true">
    <circle cx="2.5" cy="2.5" r="1.5"/>
    <circle cx="7.5" cy="2.5" r="1.5"/>
    <circle cx="2.5" cy="8" r="1.5"/>
    <circle cx="7.5" cy="8" r="1.5"/>
    <circle cx="2.5" cy="13.5" r="1.5"/>
    <circle cx="7.5" cy="13.5" r="1.5"/>
  </svg>
</div>

<style>
  .drag-handle {
    flex-shrink: 0;
    width: 1.25rem;
    display: flex;
    align-items: center;
    justify-content: center;
    color: #d1d5db;
    cursor: grab;
    opacity: 0;
    transition: opacity 0.15s;
    padding-top: 0.25rem;
    user-select: none;
  }

  .drag-handle:active {
    cursor: grabbing;
  }

  /* Reveal handle when parent block-wrapper is hovered. */
  :global(.block-wrapper:hover) .drag-handle {
    opacity: 1;
  }

  .drag-handle.visible {
    opacity: 1;
  }

  svg {
    display: block;
  }
</style>

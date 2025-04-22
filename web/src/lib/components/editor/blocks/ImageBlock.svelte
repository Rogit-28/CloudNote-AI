<script lang="ts">
  import type * as Y from 'yjs';

  interface Props {
    block: Y.Map<unknown>;
    index: number;
    focused: boolean;
    onFocus: (index: number) => void;
  }

  let { block, index, focused, onFocus }: Props = $props();

  let url = $state((block.get('url') as string) ?? '');
  let alt = $state((block.get('alt') as string) ?? '');
  let caption = $state((block.get('caption') as string) ?? '');
  let editing = $state(!url);

  function handleUrlChange(e: Event) {
    const value = (e.target as HTMLInputElement).value;
    url = value;
    block.set('url', value);
  }

  function handleAltChange(e: Event) {
    const value = (e.target as HTMLInputElement).value;
    alt = value;
    block.set('alt', value);
  }

  function handleCaptionChange(e: Event) {
    const value = (e.target as HTMLInputElement).value;
    caption = value;
    block.set('caption', value);
  }

  function applyUrl() {
    if (url.trim()) {
      editing = false;
    }
  }

  function handleKeyDown(e: KeyboardEvent) {
    if (e.key === 'Enter') {
      applyUrl();
    }
  }
</script>

<div class="image-block" class:focused onclick={() => onFocus(index)}>
  {#if editing || !url}
    <div class="image-url-input-wrapper">
      <span class="image-icon">🖼</span>
      <input
        class="image-url-input"
        type="url"
        placeholder="Paste image URL…"
        value={url}
        oninput={handleUrlChange}
        onkeydown={handleKeyDown}
        onfocus={() => onFocus(index)}
      />
      <input
        class="image-alt-input"
        type="text"
        placeholder="Alt text"
        value={alt}
        oninput={handleAltChange}
      />
      <button class="image-apply-btn" onclick={applyUrl}>Embed</button>
    </div>
  {:else}
    <figure class="image-figure">
      <img
        src={url}
        alt={alt || 'Embedded image'}
        class="image-img"
        onclick={() => { editing = true; }}
      />
      {#if caption}
        <figcaption class="image-caption">{caption}</figcaption>
      {/if}
      <input
        class="image-caption-input"
        type="text"
        placeholder="Add a caption…"
        value={caption}
        oninput={handleCaptionChange}
      />
    </figure>
  {/if}
</div>

<style>
  .image-block {
    margin: 0.25rem 0;
    border-radius: 0.5rem;
    overflow: hidden;
  }

  .image-block.focused {
    outline: 2px solid #6366f1;
    outline-offset: 2px;
  }

  .image-url-input-wrapper {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    padding: 0.75rem 1rem;
    background: #f9fafb;
    border: 1px dashed #d1d5db;
    border-radius: 0.5rem;
  }

  .image-icon {
    font-size: 1.25rem;
    flex-shrink: 0;
  }

  .image-url-input {
    flex: 1;
    border: none;
    background: transparent;
    outline: none;
    font-size: 0.9rem;
    color: #374151;
  }

  .image-alt-input {
    width: 120px;
    border: 1px solid #e5e7eb;
    border-radius: 0.25rem;
    padding: 0.25rem 0.5rem;
    font-size: 0.8rem;
    color: #6b7280;
    outline: none;
    background: white;
  }

  .image-apply-btn {
    padding: 0.25rem 0.75rem;
    font-size: 0.8rem;
    background: #6366f1;
    color: white;
    border: none;
    border-radius: 0.25rem;
    cursor: pointer;
  }

  .image-apply-btn:hover {
    background: #4f46e5;
  }

  .image-figure {
    margin: 0;
  }

  .image-img {
    display: block;
    max-width: 100%;
    height: auto;
    cursor: pointer;
    border-radius: 0.375rem;
  }

  .image-caption {
    font-size: 0.8125rem;
    color: #6b7280;
    text-align: center;
    padding: 0.375rem 0 0;
  }

  .image-caption-input {
    display: block;
    width: 100%;
    border: none;
    border-top: 1px solid #f3f4f6;
    background: transparent;
    outline: none;
    font-size: 0.8125rem;
    color: #9ca3af;
    text-align: center;
    padding: 0.375rem 0;
    box-sizing: border-box;
  }
</style>

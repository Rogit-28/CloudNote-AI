<script lang="ts">
  interface SearchResult {
    document_id: string;
    chunk_id: string;
    score: number;
    text: string;
  }

  interface Props {
    workspaceId: string;
  }

  let { workspaceId }: Props = $props();

  let query = $state('');
  let results = $state<SearchResult[]>([]);
  let isSearching = $state(false);

  async function search() {
    const q = query.trim();
    if (!q) return;

    isSearching = true;
    try {
      const response = await fetch('/api/v1/ai/search', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          query: q,
          workspace_id: workspaceId,
          limit: 10,
          threshold: 0.5,
        }),
      });

      if (response.ok) {
        const data = await response.json();
        results = data.results || [];
      }
    } catch (error) {
      console.error('Search failed:', error);
    } finally {
      isSearching = false;
    }
  }

  function handleKeydown(event: KeyboardEvent) {
    if (event.key === 'Enter') {
      event.preventDefault();
      search();
    }
  }
</script>

<div class="search-panel">
  <div class="search-input-wrapper">
    <input
      type="text"
      bind:value={query}
      onkeydown={handleKeydown}
      placeholder="Search workspace content..."
      class="search-input"
    />
    <button class="search-btn" onclick={search} disabled={isSearching}>
      {isSearching ? 'Searching...' : 'Search'}
    </button>
  </div>

  {#if results.length > 0}
    <div class="search-results">
      {#each results as result}
        <a href="/page/{result.document_id}" class="result-item">
          <div class="result-score">{(result.score * 100).toFixed(0)}%</div>
          <div class="result-text">{result.text}</div>
        </a>
      {/each}
    </div>
  {:else if query && !isSearching}
    <p class="no-results">No results found for "{query}"</p>
  {/if}
</div>

<style>
  .search-panel {
    padding: 16px;
  }

  .search-input-wrapper {
    display: flex;
    gap: 8px;
  }

  .search-input {
    flex: 1;
    padding: 8px 12px;
    border: 1px solid var(--border-color, #e2e8f0);
    border-radius: 6px;
    font-size: 14px;
    outline: none;
  }

  .search-input:focus {
    border-color: var(--accent-color, #3b82f6);
  }

  .search-btn {
    padding: 8px 16px;
    border: none;
    border-radius: 6px;
    background: var(--accent-color, #3b82f6);
    color: white;
    font-size: 14px;
    cursor: pointer;
  }

  .search-btn:disabled {
    opacity: 0.6;
  }

  .search-results {
    margin-top: 16px;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .result-item {
    display: flex;
    gap: 12px;
    padding: 10px;
    border: 1px solid var(--border-color, #e2e8f0);
    border-radius: 6px;
    text-decoration: none;
    color: inherit;
  }

  .result-item:hover {
    background: var(--bg-hover, #f8fafc);
  }

  .result-score {
    flex-shrink: 0;
    width: 40px;
    font-size: 12px;
    font-weight: 600;
    color: var(--accent-color, #3b82f6);
    text-align: center;
  }

  .result-text {
    font-size: 13px;
    line-height: 1.4;
    overflow: hidden;
    display: -webkit-box;
    -webkit-line-clamp: 3;
    -webkit-box-orient: vertical;
  }

  .no-results {
    margin-top: 16px;
    text-align: center;
    color: var(--text-secondary, #64748b);
    font-size: 14px;
  }
</style>

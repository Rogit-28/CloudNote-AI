<script lang="ts">
  import GraphVisualization from '$lib/components/graph/GraphVisualization.svelte';
  import { onMount } from 'svelte';

  interface GraphNode {
    id: string;
    label: string;
    type: string;
    description?: string;
  }

  interface GraphEdge {
    source: string;
    target: string;
    type: string;
  }

  let nodes = $state<GraphNode[]>([]);
  let edges = $state<GraphEdge[]>([]);
  let isLoading = $state(false);
  let selectedEntity = $state<string>('');
  let workspaceId = $state('default');

  async function loadGraph() {
    isLoading = true;
    try {
      const response = await fetch('/api/v1/ai/agents/graph/query', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          workspace_id: workspaceId,
          entity_name: selectedEntity || null,
          limit: 50,
        }),
      });

      if (response.ok) {
        const data = await response.json();
        nodes = data.nodes || [];
        edges = data.edges || [];
      }
    } catch (error) {
      console.error('Failed to load graph:', error);
    } finally {
      isLoading = false;
    }
  }

  function handleNodeClick(node: GraphNode) {
    selectedEntity = node.id;
  }

  onMount(() => {
    loadGraph();
  });
</script>

<svelte:head>
  <title>Knowledge Graph - CloudNote</title>
</svelte:head>

<div class="graph-page">
  <header class="page-header">
    <h1>Knowledge Graph</h1>
    <div class="controls">
      <input
        type="text"
        bind:value={selectedEntity}
        placeholder="Focus on entity..."
        class="entity-input"
      />
      <button class="reload-btn" onclick={loadGraph} disabled={isLoading}>
        {isLoading ? 'Loading...' : 'Reload'}
      </button>
    </div>
  </header>

  <div class="graph-wrapper">
    {#if nodes.length > 0}
      <GraphVisualization
        {nodes}
        {edges}
        width={1200}
        height={700}
        onNodeClick={handleNodeClick}
      />
    {:else if !isLoading}
      <div class="empty-state">
        <h3>No graph data yet</h3>
        <p>Graph entities will appear as you add content to your workspace.</p>
      </div>
    {/if}
  </div>
</div>

<style>
  .graph-page {
    max-width: 1400px;
    margin: 0 auto;
    padding: 24px;
  }

  .page-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 24px;
  }

  .page-header h1 {
    font-size: 24px;
    font-weight: 700;
    margin: 0;
  }

  .controls {
    display: flex;
    gap: 8px;
  }

  .entity-input {
    padding: 8px 12px;
    border: 1px solid var(--border-color, #e2e8f0);
    border-radius: 6px;
    font-size: 14px;
    width: 240px;
    outline: none;
  }

  .entity-input:focus {
    border-color: var(--accent-color, #3b82f6);
  }

  .reload-btn {
    padding: 8px 16px;
    border: none;
    border-radius: 6px;
    background: var(--accent-color, #3b82f6);
    color: white;
    font-size: 14px;
    cursor: pointer;
  }

  .reload-btn:disabled {
    opacity: 0.6;
  }

  .graph-wrapper {
    border: 1px solid var(--border-color, #e2e8f0);
    border-radius: 8px;
    overflow: hidden;
    min-height: 500px;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .empty-state {
    text-align: center;
    color: var(--text-secondary, #64748b);
  }

  .empty-state h3 {
    margin: 0 0 8px;
    font-size: 18px;
  }
</style>

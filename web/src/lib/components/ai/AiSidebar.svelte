<script lang="ts">
  import AiChatPanel from './AiChatPanel.svelte';
  import SearchPanel from './SearchPanel.svelte';
  import { getAiState, closeAiPanel } from '$lib/stores/ai';

  interface Props {
    workspaceId: string;
  }

  let { workspaceId }: Props = $props();
  let aiState = getAiState();
</script>

{#if aiState.isPanelOpen}
  <aside class="ai-sidebar">
    <div class="tab-bar">
      <button
        class="tab"
        class:active={aiState.activeTab === 'chat'}
        onclick={() => (aiState.activeTab = 'chat')}
      >
        Chat
      </button>
      <button
        class="tab"
        class:active={aiState.activeTab === 'search'}
        onclick={() => (aiState.activeTab = 'search')}
      >
        Search
      </button>
    </div>

    {#if aiState.activeTab === 'chat'}
      <AiChatPanel
        {workspaceId}
        bind:isOpen={aiState.isPanelOpen}
        onclose={closeAiPanel}
      />
    {:else}
      <SearchPanel {workspaceId} />
    {/if}
  </aside>
{/if}

<style>
  .ai-sidebar {
    display: flex;
    flex-direction: column;
    width: 380px;
    height: 100%;
    border-left: 1px solid var(--border-color, #e2e8f0);
    background: var(--bg-primary, #ffffff);
  }

  .tab-bar {
    display: flex;
    border-bottom: 1px solid var(--border-color, #e2e8f0);
  }

  .tab {
    flex: 1;
    padding: 10px;
    border: none;
    background: transparent;
    font-size: 13px;
    font-weight: 500;
    color: var(--text-secondary, #64748b);
    cursor: pointer;
    border-bottom: 2px solid transparent;
  }

  .tab.active {
    color: var(--accent-color, #3b82f6);
    border-bottom-color: var(--accent-color, #3b82f6);
  }

  .tab:hover:not(.active) {
    background: var(--bg-hover, #f8fafc);
  }
</style>

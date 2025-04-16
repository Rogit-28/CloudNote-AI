<script lang="ts">
  import { page } from '$app/stores';
  import { onMount } from 'svelte';
  import BlockEditor from '$lib/components/editor/BlockEditor.svelte';
  import { YjsManager, type YjsBlockData } from '$lib/yjs/index';
  import { YjsProvider } from '$lib/yjs/provider';

  const params = $derived($page.params);
  const workspaceId = $derived(params.workspaceId);
  const pageId = $derived(params.pageId);

  let blocks: YjsBlockData[] = $state([]);
  let manager: YjsManager | null = $state(null);
  let provider: YjsProvider | null = $state(null);
  let connected = $state(false);

  onMount(() => {
    const mgr = new YjsManager();
    manager = mgr;

    // Sync Yjs state → local blocks on remote changes.
    const syncToLocal = () => {
      blocks = mgr.getBlocks();
    };
    mgr.observe(syncToLocal);

    // Create WebSocket provider.
    const wsUrl = `ws://${window.location.hostname}:3001/ws/sync`;
    const prov = new YjsProvider({
      serverUrl: wsUrl,
      roomName: pageId,
      doc: mgr.doc,
    });
    provider = prov;

    // Track connection state.
    const checkConnection = setInterval(() => {
      connected = prov.connected;
    }, 1000);

    // Initial load.
    blocks = mgr.getBlocks();

    return () => {
      clearInterval(checkConnection);
      mgr.unobserve(syncToLocal);
      prov.destroy();
      mgr.destroy();
    };
  });

  function handleEditorChange(newBlocks: YjsBlockData[]) {
    if (manager) {
      manager.setBlocks(newBlocks);
    }
  }
</script>

<svelte:head>
  <title>Page — CloudNote AI</title>
</svelte:head>

<div class="editor-page">
  <div class="editor-header">
    <div class="breadcrumb">
      <a href="/workspaces/{workspaceId}">Workspace</a>
      <span class="sep">/</span>
      <span class="current">Page</span>
    </div>
    <div class="connection-status" class:online={connected}>
      {connected ? 'Connected' : 'Offline'}
    </div>
  </div>

  <BlockEditor bind:blocks onchange={handleEditorChange} />
</div>

<style>
  .editor-page {
    max-width: 860px;
    margin: 0 auto;
    padding: 1rem 2rem;
  }

  .editor-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 1.5rem;
    padding-bottom: 0.75rem;
    border-bottom: 1px solid var(--color-border, #e5e5e5);
  }

  .breadcrumb {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    font-size: 0.875rem;
    color: var(--color-text-secondary, #666);
  }

  .breadcrumb a {
    color: var(--color-primary, #3b82f6);
  }

  .sep {
    opacity: 0.4;
  }

  .connection-status {
    font-size: 0.75rem;
    padding: 0.25rem 0.75rem;
    border-radius: 9999px;
    background: var(--color-bg-secondary, #f5f5f5);
    color: var(--color-text-secondary, #666);
  }

  .connection-status.online {
    background: #10b981;
    color: white;
  }
</style>

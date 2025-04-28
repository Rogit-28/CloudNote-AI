<script>
  import TableView from "./TableView.svelte";

  let {
    database = null,
    rows = $bindable([]),
    views = [],
    activeViewId = $bindable(null),
  } = $props();

  let properties = $derived(
    database?.properties ? (typeof database.properties === "string" ? JSON.parse(database.properties) : database.properties) : []
  );

  let activeView = $derived(views.find((v) => v.id === activeViewId) ?? views[0] ?? null);
  let viewConfig = $derived(activeView?.config ? (typeof activeView.config === "string" ? JSON.parse(activeView.config) : activeView.config) : {});

  function handleUpdateCell(rowId, propId, value) {
    rows = rows.map((r) => r.id === rowId ? { ...r, cells: { ...r.cells, [propId]: value } } : r);
  }
  function handleAddRow() {
    const newRow = { id: crypto.randomUUID(), database_id: database?.id, cells: {}, position: rows.length, created_at: new Date().toISOString(), updated_at: new Date().toISOString() };
    rows = [...rows, newRow];
  }
  function handleDeleteRow(rowId) { rows = rows.filter((r) => r.id !== rowId); }
</script>

{#if database}
  <div class="database-page">
    <header class="db-header">
      <h2>{database.title}</h2>
      {#if database.description}<p class="db-description">{database.description}</p>{/if}
    </header>
    {#if views.length > 0}
      <nav class="view-tabs">
        {#each views as view}
          <button class="view-tab" class:active={activeView?.id === view.id} onclick={() => (activeViewId = view.id)}>{view.name}</button>
        {/each}
      </nav>
    {/if}
    <div class="view-container">
      {#if !activeView || activeView.view_type === "table"}
        <TableView {rows} {properties} onUpdateCell={handleUpdateCell} onAddRow={handleAddRow} onDeleteRow={handleDeleteRow} columnWidths={viewConfig.column_widths ?? {}} />
      {:else}
        <p class="view-placeholder">{activeView.view_type} view coming soon</p>
      {/if}
    </div>
  </div>
{:else}
  <p>No database loaded.</p>
{/if}

<style>
  .database-page { padding: 1rem; max-width: 1200px; margin: 0 auto; }
  .db-header h2 { margin: 0 0 0.25rem; font-size: 1.5rem; }
  .db-description { color: var(--color-text-secondary, #666); margin: 0 0 1rem; }
  .view-tabs { display: flex; gap: 0; border-bottom: 1px solid var(--color-border, #e5e5e5); margin-bottom: 1rem; }
  .view-tab { padding: 0.5rem 1rem; background: transparent; border: none; border-bottom: 2px solid transparent; cursor: pointer; font: inherit; color: var(--color-text-secondary, #666); }
  .view-tab.active { color: var(--color-primary, #2563eb); border-bottom-color: var(--color-primary, #2563eb); }
  .view-tab:hover:not(.active) { color: var(--color-text-primary, #333); }
  .view-placeholder { padding: 2rem; text-align: center; color: var(--color-text-secondary, #666); }
</style>

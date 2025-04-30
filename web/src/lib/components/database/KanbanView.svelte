<script>
  let {
    rows = [],
    properties = [],
    groupByProperty = null,
    onUpdateCell,
    onAddRow,
    onMoveRow,
  } = $props();

  let groups = $derived(computeGroups());
  let draggedRow = $state(null);

  function computeGroups() {
    if (!groupByProperty) return { "All": rows };
    const prop = properties.find((p) => p.id === groupByProperty);
    const options = prop?.options?.map((o) => o.name) ?? [];
    const result = {};
    for (const opt of options) result[opt] = [];
    result["No Value"] = [];
    for (const row of rows) {
      const val = row.cells?.[groupByProperty];
      const key = val ? String(val) : "No Value";
      if (!result[key]) result[key] = [];
      result[key].push(row);
    }
    return result;
  }

  function handleDragStart(e, row) { draggedRow = row; e.dataTransfer.effectAllowed = "move"; }
  function handleDragOver(e) { e.preventDefault(); e.dataTransfer.dropEffect = "move"; }
  function handleDrop(e, groupName) { e.preventDefault(); if (draggedRow && groupByProperty) onMoveRow?.(draggedRow.id, groupName); draggedRow = null; }

  function getTitleProp() { return properties.find((p) => p.property_type === "title"); }
  function getRowTitle(row) { const tp = getTitleProp(); return tp ? (row.cells?.[tp.id] ?? "Untitled") : "Untitled"; }
</script>

<div class="kanban-view">
  {#each Object.entries(groups) as [groupName, groupRows]}
    <div class="kanban-column" ondragover={handleDragOver} ondrop={(e) => handleDrop(e, groupName)}>
      <div class="column-header">
        <span class="column-name">{groupName}</span>
        <span class="column-count">{groupRows.length}</span>
      </div>
      <div class="column-cards">
        {#each groupRows as row}
          <div class="kanban-card" draggable="true" ondragstart={(e) => handleDragStart(e, row)}>
            <div class="card-title">{getRowTitle(row)}</div>
            {#each properties.filter((p) => p.property_type !== "title" && p.id !== groupByProperty).slice(0, 3) as prop}
              {#if row.cells?.[prop.id] != null}
                <div class="card-field"><span class="field-label">{prop.name}:</span> <span class="field-value">{row.cells[prop.id]}</span></div>
              {/if}
            {/each}
          </div>
        {/each}
      </div>
      <button class="add-card-btn" onclick={onAddRow}>+ Add</button>
    </div>
  {/each}
</div>

<style>
  .kanban-view { display: flex; gap: 1rem; overflow-x: auto; padding: 0.5rem 0; min-height: 400px; }
  .kanban-column { flex: 0 0 280px; background: var(--color-bg-secondary, #f5f5f5); border-radius: 8px; padding: 0.75rem; display: flex; flex-direction: column; }
  .column-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.75rem; padding-bottom: 0.5rem; border-bottom: 2px solid var(--color-border, #e5e5e5); }
  .column-name { font-weight: 600; font-size: 0.875rem; }
  .column-count { font-size: 0.75rem; color: var(--color-text-tertiary, #999); background: var(--color-bg-tertiary, #eee); padding: 0.125rem 0.5rem; border-radius: 9999px; }
  .column-cards { flex: 1; display: flex; flex-direction: column; gap: 0.5rem; min-height: 100px; }
  .kanban-card { background: white; border-radius: 6px; padding: 0.75rem; box-shadow: 0 1px 3px rgba(0,0,0,0.08); cursor: grab; transition: box-shadow 0.15s; }
  .kanban-card:hover { box-shadow: 0 2px 6px rgba(0,0,0,0.12); }
  .kanban-card:active { cursor: grabbing; opacity: 0.8; }
  .card-title { font-weight: 600; margin-bottom: 0.25rem; }
  .card-field { font-size: 0.8rem; color: var(--color-text-secondary, #666); }
  .field-label { color: var(--color-text-tertiary, #999); }
  .add-card-btn { margin-top: 0.5rem; padding: 0.375rem 0.75rem; background: transparent; border: 1px dashed var(--color-border, #ccc); border-radius: 4px; cursor: pointer; font: inherit; font-size: 0.8rem; color: var(--color-text-secondary, #666); }
  .add-card-btn:hover { background: white; }
</style>

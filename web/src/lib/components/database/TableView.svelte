<script>
  let {
    rows = [],
    properties = [],
    onUpdateCell,
    onAddRow,
    onDeleteRow,
    columnWidths = {},
  } = $props();

  let editingCell = $state(null);
  let editValue = $state("");

  function startEdit(rowId, propId, currentValue) {
    editingCell = { rowId, propId };
    editValue = currentValue ?? "";
  }

  function commitEdit() {
    if (editingCell) {
      onUpdateCell?.(editingCell.rowId, editingCell.propId, editValue);
      editingCell = null;
      editValue = "";
    }
  }

  function handleKeydown(e) {
    if (e.key === "Enter") commitEdit();
    else if (e.key === "Escape") { editingCell = null; editValue = ""; }
  }

  function getColumnWidth(propId) {
    return columnWidths[propId] ?? 180;
  }

  function renderCellValue(value, propType) {
    if (value === null || value === undefined) return "";
    if (propType === "checkbox") return value ? "\u2705" : "\u2B1C";
    if (propType === "multi_select" && Array.isArray(value)) return value.join(", ");
    if (propType === "date" && value) {
      try { return new Date(value).toLocaleDateString(); } catch { return String(value); }
    }
    return String(value);
  }
</script>

<div class="table-view">
  <table>
    <thead>
      <tr>
        {#each properties as prop}
          <th style="width: {getColumnWidth(prop.id)}px; min-width: {getColumnWidth(prop.id)}px">
            <span class="prop-name">{prop.name}</span>
            <span class="prop-type">{prop.property_type}</span>
          </th>
        {/each}
        <th class="actions-col">Actions</th>
      </tr>
    </thead>
    <tbody>
      {#each rows as row}
        <tr>
          {#each properties as prop}
            <td
              onclick={() => startEdit(row.id, prop.id, row.cells?.[prop.id])}
              class:editing={editingCell?.rowId === row.id && editingCell?.propId === prop.id}
            >
              {#if editingCell?.rowId === row.id && editingCell?.propId === prop.id}
                {#if prop.property_type === "checkbox"}
                  <input type="checkbox" checked={!!editValue}
                    onchange={(e) => { editValue = e.target.checked; commitEdit(); }} />
                {:else}
                  <input type="text" bind:value={editValue}
                    onkeydown={handleKeydown} onblur={commitEdit} />
                {/if}
              {:else}
                <span class="cell-value">{renderCellValue(row.cells?.[prop.id], prop.property_type)}</span>
              {/if}
            </td>
          {/each}
          <td class="actions-col">
            <button class="row-delete" onclick={() => onDeleteRow?.(row.id)}>&times;</button>
          </td>
        </tr>
      {/each}
    </tbody>
  </table>
  <button class="add-row-btn" onclick={onAddRow}>+ New Row</button>
</div>

<style>
  .table-view { overflow-x: auto; font-size: 0.875rem; }
  table { width: 100%; border-collapse: collapse; table-layout: fixed; }
  th, td { border: 1px solid var(--color-border, #e5e5e5); padding: 0.5rem 0.75rem; text-align: left; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  th { background: var(--color-bg-secondary, #fafafa); font-weight: 600; position: sticky; top: 0; z-index: 1; }
  .prop-type { font-size: 0.7rem; color: var(--color-text-tertiary, #999); margin-left: 0.25rem; }
  td.editing { padding: 0; background: var(--color-bg-highlight, #fffde7); }
  td.editing input[type="text"] { width: 100%; padding: 0.5rem 0.75rem; border: none; outline: 2px solid var(--color-primary, #2563eb); font: inherit; background: transparent; }
  .cell-value { cursor: text; }
  .actions-col { width: 60px; min-width: 60px; text-align: center; }
  .row-delete { background: none; border: none; color: var(--color-text-tertiary, #999); cursor: pointer; font-size: 1.1rem; padding: 0; }
  .row-delete:hover { color: #ef4444; }
  .add-row-btn { display: block; width: 100%; padding: 0.5rem; background: transparent; border: 1px dashed var(--color-border, #e5e5e5); border-top: none; color: var(--color-text-secondary, #666); cursor: pointer; font: inherit; text-align: left; }
  .add-row-btn:hover { background: var(--color-bg-secondary, #fafafa); color: var(--color-text-primary, #333); }
  tr:hover td { background: var(--color-bg-hover, #f9fafb); }
</style>

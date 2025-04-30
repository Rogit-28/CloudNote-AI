<script>
  let { rows = [], properties = [], onSelectRow } = $props();
  function getTitleProp() { return properties.find((p) => p.property_type === "title"); }
  function getRowTitle(row) { const tp = getTitleProp(); return tp ? (row.cells?.[tp.id] ?? "Untitled") : "Untitled"; }
</script>

<div class="list-view">
  {#each rows as row}
    <div class="list-item" onclick={() => onSelectRow?.(row.id)}>
      <span class="item-title">{getRowTitle(row)}</span>
      <div class="item-tags">
        {#each properties.filter((p) => p.property_type !== "title").slice(0, 4) as prop}
          {#if row.cells?.[prop.id] != null}<span class="item-tag">{prop.name}: {row.cells[prop.id]}</span>{/if}
        {/each}
      </div>
    </div>
  {/each}
</div>

<style>
  .list-view { display: flex; flex-direction: column; }
  .list-item { display: flex; align-items: center; gap: 1rem; padding: 0.625rem 0.75rem; border-bottom: 1px solid var(--color-border, #f0f0f0); cursor: pointer; transition: background 0.1s; }
  .list-item:hover { background: var(--color-bg-hover, #f9fafb); }
  .item-title { font-weight: 500; flex-shrink: 0; }
  .item-tags { display: flex; gap: 0.5rem; flex-wrap: wrap; overflow: hidden; }
  .item-tag { font-size: 0.75rem; padding: 0.125rem 0.5rem; background: var(--color-bg-secondary, #f5f5f5); border-radius: 9999px; color: var(--color-text-secondary, #666); white-space: nowrap; }
</style>

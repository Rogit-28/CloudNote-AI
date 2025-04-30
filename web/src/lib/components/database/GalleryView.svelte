<script>
  let { rows = [], properties = [], onSelectRow } = $props();
  function getTitleProp() { return properties.find((p) => p.property_type === "title"); }
  function getRowTitle(row) { const tp = getTitleProp(); return tp ? (row.cells?.[tp.id] ?? "Untitled") : "Untitled"; }
  function getImageUrl(row) { const up = properties.find((p) => p.property_type === "url"); return up ? row.cells?.[up.id] : null; }
  function getPreviewProps(row) { return properties.filter((p) => p.property_type !== "title").slice(0, 3).map((p) => ({ name: p.name, value: row.cells?.[p.id] })).filter((x) => x.value != null); }
</script>

<div class="gallery-view">
  {#each rows as row}
    <div class="gallery-card" onclick={() => onSelectRow?.(row.id)}>
      <div class="card-cover">{#if getImageUrl(row)}<img src={getImageUrl(row)} alt={getRowTitle(row)} />{:else}<div class="cover-placeholder"></div>{/if}</div>
      <div class="card-body">
        <h4 class="card-title">{getRowTitle(row)}</h4>
        {#each getPreviewProps(row) as field}<div class="card-field"><span class="field-label">{field.name}</span> <span class="field-value">{field.value}</span></div>{/each}
      </div>
    </div>
  {/each}
</div>

<style>
  .gallery-view { display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap: 1rem; padding: 0.5rem 0; }
  .gallery-card { border: 1px solid var(--color-border, #e5e5e5); border-radius: 8px; overflow: hidden; cursor: pointer; transition: box-shadow 0.15s; }
  .gallery-card:hover { box-shadow: 0 2px 8px rgba(0,0,0,0.1); }
  .card-cover { height: 140px; overflow: hidden; background: var(--color-bg-secondary, #f5f5f5); }
  .card-cover img { width: 100%; height: 100%; object-fit: cover; }
  .cover-placeholder { width: 100%; height: 100%; background: linear-gradient(135deg, #f0f0f0, #e0e0e0); }
  .card-body { padding: 0.75rem; }
  .card-title { margin: 0 0 0.375rem; font-size: 0.9rem; font-weight: 600; }
  .card-field { font-size: 0.75rem; display: flex; gap: 0.25rem; margin-bottom: 0.125rem; }
  .field-label { color: var(--color-text-tertiary, #999); }
  .field-value { color: var(--color-text-secondary, #666); }
</style>

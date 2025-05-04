<script>
  let { activeTool = "select", onToolChange, onUndo, onRedo, zoom = 1, onZoomChange } = $props();
  const tools = [
    { id: "select", label: "Select", icon: "\u25C7" },
    { id: "rectangle", label: "Rectangle", icon: "\u25A1" },
    { id: "ellipse", label: "Ellipse", icon: "\u25CB" },
    { id: "triangle", label: "Triangle", icon: "\u25B3" },
    { id: "diamond", label: "Diamond", icon: "\u25C7" },
    { id: "connector", label: "Connector", icon: "\u2192" },
    { id: "sticky", label: "Sticky", icon: "\u25A3" },
    { id: "freehand", label: "Draw", icon: "\u270E" },
    { id: "frame", label: "Frame", icon: "\u2610" },
    { id: "text", label: "Text", icon: "T" },
  ];
  function zoomIn() { onZoomChange?.(Math.min(5, zoom * 1.2)); }
  function zoomOut() { onZoomChange?.(Math.max(0.1, zoom / 1.2)); }
  function resetZoom() { onZoomChange?.(1); }
</script>

<div class="canvas-toolbar">
  <div class="tool-group">
    {#each tools as tool}
      <button class="tool-btn" class:active={activeTool === tool.id} onclick={() => onToolChange?.(tool.id)} title={tool.label}>{tool.icon}</button>
    {/each}
  </div>
  <div class="separator"></div>
  <div class="tool-group">
    <button class="tool-btn" onclick={onUndo} title="Undo">&#8617;</button>
    <button class="tool-btn" onclick={onRedo} title="Redo">&#8618;</button>
  </div>
  <div class="separator"></div>
  <div class="tool-group zoom-group">
    <button class="tool-btn" onclick={zoomOut} title="Zoom out">&minus;</button>
    <button class="zoom-label" onclick={resetZoom}>{Math.round(zoom * 100)}%</button>
    <button class="tool-btn" onclick={zoomIn} title="Zoom in">&plus;</button>
  </div>
</div>

<style>
  .canvas-toolbar { display: flex; align-items: center; gap: 0.25rem; padding: 0.375rem 0.5rem; background: white; border-bottom: 1px solid var(--color-border, #e5e5e5); flex-shrink: 0; }
  .tool-group { display: flex; gap: 2px; }
  .separator { width: 1px; height: 24px; background: var(--color-border, #e5e5e5); margin: 0 0.375rem; }
  .tool-btn { width: 32px; height: 32px; display: flex; align-items: center; justify-content: center; border: 1px solid transparent; border-radius: 4px; background: transparent; cursor: pointer; font-size: 1rem; color: var(--color-text-primary, #333); transition: background 0.1s; }
  .tool-btn:hover { background: var(--color-bg-secondary, #f5f5f5); }
  .tool-btn.active { background: var(--color-primary-light, #dbeafe); border-color: var(--color-primary, #2563eb); color: var(--color-primary, #2563eb); }
  .zoom-label { min-width: 48px; height: 32px; display: flex; align-items: center; justify-content: center; border: none; background: transparent; cursor: pointer; font-size: 0.8rem; color: var(--color-text-secondary, #666); }
</style>

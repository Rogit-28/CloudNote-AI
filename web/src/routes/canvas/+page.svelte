<script>
  import CanvasRenderer from "$lib/components/canvas/CanvasRenderer.svelte";
  import CanvasToolbar from "$lib/components/canvas/CanvasToolbar.svelte";

  let objects = $state([
    { id: "demo-rect", object_type: "shape", shape_kind: "rectangle", bounds: { x: 100, y: 100, width: 200, height: 120 }, rotation: 0, z_index: 1, text: "Welcome to Canvas", style: { fill: "#dbeafe", stroke: "#2563eb" }, points: [], children: [] },
    { id: "demo-ellipse", object_type: "shape", shape_kind: "ellipse", bounds: { x: 400, y: 150, width: 160, height: 100 }, rotation: 0, z_index: 2, text: "Ideas", style: { fill: "#fef08a", stroke: "#ca8a04" }, points: [], children: [] },
    { id: "demo-connector", object_type: "connector", connector_kind: "straight", bounds: { x: 0, y: 0, width: 0, height: 0 }, from_id: "demo-rect", to_id: "demo-ellipse", from_point: { x: 300, y: 160 }, to_point: { x: 400, y: 200 }, rotation: 0, z_index: 0, text: "", style: { stroke: "#666" }, points: [], children: [] },
    { id: "demo-sticky", object_type: "sticky", bounds: { x: 200, y: 320, width: 180, height: 140 }, rotation: 0, z_index: 3, text: "This is a sticky note.", style: { fill: "#fef08a", stroke: "#e5e5e5" }, points: [], children: [] },
  ]);

  let viewport = $state({ x: 0, y: 0, zoom: 1 });
  let selectedIds = $state(new Set());
  let activeTool = $state("select");

  function handleSelect(id) { selectedIds = id ? new Set([id]) : new Set(); }
  function handleMoveObject(id, dx, dy) {
    objects = objects.map((obj) => obj.id === id ? { ...obj, bounds: { ...obj.bounds, x: obj.bounds.x + dx, y: obj.bounds.y + dy } } : obj);
  }
  function handleViewportChange(vp) { viewport = vp; }
  function handleToolChange(tool) { activeTool = tool; }
  function handleZoomChange(z) { viewport = { ...viewport, zoom: z }; }
</script>

<div class="canvas-page">
  <CanvasToolbar {activeTool} onToolChange={handleToolChange} zoom={viewport.zoom} onZoomChange={handleZoomChange} />
  <div class="canvas-area">
    <CanvasRenderer {objects} bind:viewport {selectedIds} onSelect={handleSelect} onMoveObject={handleMoveObject} onViewportChange={handleViewportChange} />
  </div>
</div>

<style>
  .canvas-page { display: flex; flex-direction: column; height: 100vh; overflow: hidden; }
  .canvas-area { flex: 1; position: relative; overflow: hidden; }
</style>

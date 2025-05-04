<script>
  let {
    objects = [],
    viewport = $bindable({ x: 0, y: 0, zoom: 1 }),
    selectedIds = new Set(),
    onSelect,
    onMoveObject,
    onViewportChange,
  } = $props();

  let canvasEl = $state(null);
  let ctx = $state(null);
  let isDragging = $state(false);
  let isPanning = $state(false);
  let dragStart = $state({ x: 0, y: 0 });
  let dragTarget = $state(null);

  $effect(() => { if (canvasEl) { ctx = canvasEl.getContext("2d"); resizeCanvas(); draw(); } });
  $effect(() => { if (ctx && objects) draw(); });

  function resizeCanvas() {
    if (!canvasEl) return;
    const rect = canvasEl.parentElement?.getBoundingClientRect();
    if (rect) { canvasEl.width = rect.width; canvasEl.height = rect.height; }
  }

  function screenToCanvas(sx, sy) {
    return { x: (sx - viewport.x) / viewport.zoom, y: (sy - viewport.y) / viewport.zoom };
  }

  function hitTest(cx, cy) {
    for (let i = objects.length - 1; i >= 0; i--) {
      const b = objects[i].bounds;
      if (cx >= b.x && cx <= b.x + b.width && cy >= b.y && cy <= b.y + b.height) return objects[i];
    }
    return null;
  }

  function draw() {
    if (!ctx || !canvasEl) return;
    const w = canvasEl.width, h = canvasEl.height;
    ctx.clearRect(0, 0, w, h);
    ctx.save();
    ctx.translate(viewport.x, viewport.y);
    ctx.scale(viewport.zoom, viewport.zoom);
    drawGrid(w, h);
    for (const obj of objects) drawObject(obj);
    for (const id of selectedIds) { const obj = objects.find((o) => o.id === id); if (obj) drawSelection(obj); }
    ctx.restore();
  }

  function drawGrid(w, h) {
    const gs = 20;
    ctx.strokeStyle = "#f0f0f0";
    ctx.lineWidth = 1 / viewport.zoom;
    const sx = Math.floor(-viewport.x / viewport.zoom / gs) * gs;
    const sy = Math.floor(-viewport.y / viewport.zoom / gs) * gs;
    const ex = sx + w / viewport.zoom + gs, ey = sy + h / viewport.zoom + gs;
    ctx.beginPath();
    for (let x = sx; x < ex; x += gs) { ctx.moveTo(x, sy); ctx.lineTo(x, ey); }
    for (let y = sy; y < ey; y += gs) { ctx.moveTo(sx, y); ctx.lineTo(ex, y); }
    ctx.stroke();
  }

  function drawObject(obj) {
    const b = obj.bounds;
    const fill = obj.style?.fill ?? "#ffffff";
    const stroke = obj.style?.stroke ?? "#333333";
    ctx.fillStyle = fill; ctx.strokeStyle = stroke; ctx.lineWidth = (obj.style?.lineWidth ?? 2) / viewport.zoom;
    if (obj.object_type === "shape") drawShape(obj, b);
    else if (obj.object_type === "sticky") drawSticky(obj, b);
    else if (obj.object_type === "connector") drawConnector(obj);
    else if (obj.object_type === "freehand") drawFreehand(obj);
    else if (obj.object_type === "frame") drawFrame(obj, b);
    else { ctx.fillRect(b.x, b.y, b.width, b.height); ctx.strokeRect(b.x, b.y, b.width, b.height); }
  }

  function drawShape(obj, b) {
    const sk = obj.shape_kind;
    if (sk === "rectangle") { ctx.fillRect(b.x, b.y, b.width, b.height); ctx.strokeRect(b.x, b.y, b.width, b.height); }
    else if (sk === "ellipse") { ctx.beginPath(); ctx.ellipse(b.x+b.width/2, b.y+b.height/2, b.width/2, b.height/2, 0, 0, Math.PI*2); ctx.fill(); ctx.stroke(); }
    else if (sk === "triangle") { ctx.beginPath(); ctx.moveTo(b.x+b.width/2, b.y); ctx.lineTo(b.x+b.width, b.y+b.height); ctx.lineTo(b.x, b.y+b.height); ctx.closePath(); ctx.fill(); ctx.stroke(); }
    else if (sk === "diamond") { ctx.beginPath(); ctx.moveTo(b.x+b.width/2, b.y); ctx.lineTo(b.x+b.width, b.y+b.height/2); ctx.lineTo(b.x+b.width/2, b.y+b.height); ctx.lineTo(b.x, b.y+b.height/2); ctx.closePath(); ctx.fill(); ctx.stroke(); }
    if (obj.text) { ctx.fillStyle = obj.style?.textColor ?? "#333"; ctx.font = ((obj.style?.fontSize ?? 14) / viewport.zoom) + "px sans-serif"; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillText(obj.text, b.x+b.width/2, b.y+b.height/2, b.width-8); }
  }

  function drawSticky(obj, b) {
    ctx.fillStyle = obj.style?.fill ?? "#fef08a"; ctx.shadowColor = "rgba(0,0,0,0.1)"; ctx.shadowBlur = 4;
    ctx.fillRect(b.x, b.y, b.width, b.height); ctx.shadowBlur = 0; ctx.strokeRect(b.x, b.y, b.width, b.height);
    if (obj.text) { ctx.fillStyle = "#333"; ctx.font = (14/viewport.zoom)+"px sans-serif"; ctx.textAlign = "left"; ctx.textBaseline = "top"; ctx.fillText(obj.text, b.x+8, b.y+8, b.width-16); }
  }

  function drawConnector(obj) {
    const from = obj.from_point ?? {x:0,y:0}, to = obj.to_point ?? {x:100,y:100};
    ctx.beginPath();
    if (obj.connector_kind === "curved") { const mx=(from.x+to.x)/2; ctx.moveTo(from.x, from.y); ctx.quadraticCurveTo(mx, from.y, to.x, to.y); }
    else if (obj.connector_kind === "elbow") { const mx=(from.x+to.x)/2; ctx.moveTo(from.x, from.y); ctx.lineTo(mx, from.y); ctx.lineTo(mx, to.y); ctx.lineTo(to.x, to.y); }
    else { ctx.moveTo(from.x, from.y); ctx.lineTo(to.x, to.y); }
    ctx.stroke();
    const angle = Math.atan2(to.y-from.y, to.x-from.x), al = 10/viewport.zoom;
    ctx.beginPath(); ctx.moveTo(to.x, to.y); ctx.lineTo(to.x-al*Math.cos(angle-0.3), to.y-al*Math.sin(angle-0.3)); ctx.lineTo(to.x-al*Math.cos(angle+0.3), to.y-al*Math.sin(angle+0.3)); ctx.closePath(); ctx.fillStyle = ctx.strokeStyle; ctx.fill();
  }

  function drawFreehand(obj) {
    if (!obj.points || obj.points.length < 2) return;
    ctx.beginPath(); ctx.moveTo(obj.points[0].x, obj.points[0].y);
    for (let i = 1; i < obj.points.length; i++) ctx.lineTo(obj.points[i].x, obj.points[i].y);
    ctx.stroke();
  }

  function drawFrame(obj, b) {
    ctx.strokeStyle = "#aaa"; ctx.setLineDash([5,5]); ctx.strokeRect(b.x, b.y, b.width, b.height); ctx.setLineDash([]);
    if (obj.text) { ctx.fillStyle = "#999"; ctx.font = (12/viewport.zoom)+"px sans-serif"; ctx.textAlign = "left"; ctx.textBaseline = "bottom"; ctx.fillText(obj.text, b.x+4, b.y-4); }
  }

  function drawSelection(obj) {
    const b = obj.bounds, pad = 4/viewport.zoom;
    ctx.strokeStyle = "#2563eb"; ctx.lineWidth = 2/viewport.zoom; ctx.setLineDash([4/viewport.zoom, 4/viewport.zoom]);
    ctx.strokeRect(b.x-pad, b.y-pad, b.width+pad*2, b.height+pad*2); ctx.setLineDash([]);
    const hs = 6/viewport.zoom; ctx.fillStyle = "#2563eb";
    for (const [cx,cy] of [[b.x-pad,b.y-pad],[b.x+b.width+pad-hs,b.y-pad],[b.x-pad,b.y+b.height+pad-hs],[b.x+b.width+pad-hs,b.y+b.height+pad-hs]]) ctx.fillRect(cx, cy, hs, hs);
  }

  function handleMouseDown(e) {
    const rect = canvasEl.getBoundingClientRect();
    const sx = e.clientX - rect.left, sy = e.clientY - rect.top;
    const cp = screenToCanvas(sx, sy);
    if (e.button === 1 || (e.button === 0 && e.altKey)) { isPanning = true; dragStart = {x: e.clientX, y: e.clientY}; return; }
    const hit = hitTest(cp.x, cp.y);
    if (hit) { onSelect?.(hit.id); isDragging = true; dragTarget = hit.id; dragStart = {x: cp.x, y: cp.y}; }
    else onSelect?.(null);
  }

  function handleMouseMove(e) {
    if (isPanning) {
      const dx = e.clientX - dragStart.x, dy = e.clientY - dragStart.y;
      viewport = { ...viewport, x: viewport.x + dx, y: viewport.y + dy };
      onViewportChange?.(viewport); dragStart = {x: e.clientX, y: e.clientY}; return;
    }
    if (isDragging && dragTarget) {
      const rect = canvasEl.getBoundingClientRect();
      const cp = screenToCanvas(e.clientX - rect.left, e.clientY - rect.top);
      onMoveObject?.(dragTarget, cp.x - dragStart.x, cp.y - dragStart.y);
      dragStart = {x: cp.x, y: cp.y};
    }
  }

  function handleMouseUp() { isDragging = false; isPanning = false; dragTarget = null; }

  function handleWheel(e) {
    e.preventDefault();
    const rect = canvasEl.getBoundingClientRect();
    const mx = e.clientX - rect.left, my = e.clientY - rect.top;
    const zf = e.deltaY > 0 ? 0.95 : 1.05;
    const nz = Math.max(0.1, Math.min(5, viewport.zoom * zf));
    const wx = (mx - viewport.x) / viewport.zoom, wy = (my - viewport.y) / viewport.zoom;
    viewport = { x: mx - wx * nz, y: my - wy * nz, zoom: nz };
    onViewportChange?.(viewport);
  }
</script>

<svelte:window onresize={resizeCanvas} />
<div class="canvas-container">
  <canvas bind:this={canvasEl} onmousedown={handleMouseDown} onmousemove={handleMouseMove} onmouseup={handleMouseUp} onmouseleave={handleMouseUp} onwheel={handleWheel} oncontextmenu={(e) => e.preventDefault()}></canvas>
</div>

<style>
  .canvas-container { width: 100%; height: 100%; overflow: hidden; position: relative; background: #fbfbfb; }
  canvas { display: block; cursor: crosshair; }
</style>

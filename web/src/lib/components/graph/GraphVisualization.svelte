<script lang="ts">
  import { onMount, onDestroy } from 'svelte';

  interface GraphNode {
    id: string;
    label: string;
    type: string;
    description?: string;
    x?: number;
    y?: number;
    vx?: number;
    vy?: number;
  }

  interface GraphEdge {
    source: string;
    target: string;
    type: string;
  }

  interface Props {
    nodes: GraphNode[];
    edges: GraphEdge[];
    width?: number;
    height?: number;
    onNodeClick?: (node: GraphNode) => void;
  }

  let { nodes, edges, width = 800, height = 600, onNodeClick }: Props = $props();

  let canvas = $state<HTMLCanvasElement | null>(null);
  let selectedNode = $state<GraphNode | null>(null);
  let hoveredNode = $state<GraphNode | null>(null);
  let isDragging = $state(false);
  let dragNode = $state<GraphNode | null>(null);
  let animationFrame = $state<number>(0);

  // Force simulation parameters
  const REPULSION = 5000;
  const ATTRACTION = 0.01;
  const DAMPING = 0.9;
  const CENTER_GRAVITY = 0.01;

  const TYPE_COLORS: Record<string, string> = {
    person: '#3b82f6',
    concept: '#8b5cf6',
    tool: '#f59e0b',
    project: '#22c55e',
    location: '#ef4444',
    org: '#06b6d4',
  };

  function initializePositions() {
    for (const node of nodes) {
      if (node.x === undefined) {
        node.x = width / 2 + (Math.random() - 0.5) * width * 0.5;
        node.y = height / 2 + (Math.random() - 0.5) * height * 0.5;
        node.vx = 0;
        node.vy = 0;
      }
    }
  }

  function simulate() {
    const nodeMap = new Map(nodes.map((n) => [n.id, n]));

    // Repulsion between nodes
    for (let i = 0; i < nodes.length; i++) {
      for (let j = i + 1; j < nodes.length; j++) {
        const a = nodes[i];
        const b = nodes[j];
        const dx = (b.x || 0) - (a.x || 0);
        const dy = (b.y || 0) - (a.y || 0);
        const dist = Math.sqrt(dx * dx + dy * dy) || 1;
        const force = REPULSION / (dist * dist);

        const fx = (dx / dist) * force;
        const fy = (dy / dist) * force;

        a.vx = (a.vx || 0) - fx;
        a.vy = (a.vy || 0) - fy;
        b.vx = (b.vx || 0) + fx;
        b.vy = (b.vy || 0) + fy;
      }
    }

    // Attraction along edges
    for (const edge of edges) {
      const source = nodeMap.get(edge.source);
      const target = nodeMap.get(edge.target);
      if (!source || !target) continue;

      const dx = (target.x || 0) - (source.x || 0);
      const dy = (target.y || 0) - (source.y || 0);

      source.vx = (source.vx || 0) + dx * ATTRACTION;
      source.vy = (source.vy || 0) + dy * ATTRACTION;
      target.vx = (target.vx || 0) - dx * ATTRACTION;
      target.vy = (target.vy || 0) - dy * ATTRACTION;
    }

    // Center gravity + damping + update positions
    for (const node of nodes) {
      if (node === dragNode) continue;

      const cx = width / 2 - (node.x || 0);
      const cy = height / 2 - (node.y || 0);
      node.vx = ((node.vx || 0) + cx * CENTER_GRAVITY) * DAMPING;
      node.vy = ((node.vy || 0) + cy * CENTER_GRAVITY) * DAMPING;

      node.x = (node.x || 0) + (node.vx || 0);
      node.y = (node.y || 0) + (node.vy || 0);

      // Keep in bounds
      node.x = Math.max(30, Math.min(width - 30, node.x));
      node.y = Math.max(30, Math.min(height - 30, node.y));
    }
  }

  function draw() {
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    ctx.clearRect(0, 0, width, height);

    const nodeMap = new Map(nodes.map((n) => [n.id, n]));

    // Draw edges
    ctx.strokeStyle = '#cbd5e1';
    ctx.lineWidth = 1;
    for (const edge of edges) {
      const source = nodeMap.get(edge.source);
      const target = nodeMap.get(edge.target);
      if (!source || !target) continue;

      ctx.beginPath();
      ctx.moveTo(source.x || 0, source.y || 0);
      ctx.lineTo(target.x || 0, target.y || 0);
      ctx.stroke();

      // Edge label
      const mx = ((source.x || 0) + (target.x || 0)) / 2;
      const my = ((source.y || 0) + (target.y || 0)) / 2;
      ctx.fillStyle = '#94a3b8';
      ctx.font = '10px system-ui';
      ctx.textAlign = 'center';
      ctx.fillText(edge.type, mx, my - 4);
    }

    // Draw nodes
    for (const node of nodes) {
      const color = TYPE_COLORS[node.type] || '#6b7280';
      const radius = node === selectedNode || node === hoveredNode ? 10 : 7;

      ctx.beginPath();
      ctx.arc(node.x || 0, node.y || 0, radius, 0, Math.PI * 2);
      ctx.fillStyle = color;
      ctx.fill();

      if (node === selectedNode) {
        ctx.strokeStyle = '#1e293b';
        ctx.lineWidth = 2;
        ctx.stroke();
      }

      // Label
      ctx.fillStyle = '#1e293b';
      ctx.font = '12px system-ui';
      ctx.textAlign = 'center';
      ctx.fillText(node.label, node.x || 0, (node.y || 0) + radius + 14);
    }
  }

  function loop() {
    simulate();
    draw();
    animationFrame = requestAnimationFrame(loop);
  }

  function getNodeAt(x: number, y: number): GraphNode | null {
    for (const node of nodes) {
      const dx = (node.x || 0) - x;
      const dy = (node.y || 0) - y;
      if (dx * dx + dy * dy < 200) return node;
    }
    return null;
  }

  function handleMouseDown(e: MouseEvent) {
    if (!canvas) return;
    const rect = canvas.getBoundingClientRect();
    const x = e.clientX - rect.left;
    const y = e.clientY - rect.top;

    const node = getNodeAt(x, y);
    if (node) {
      isDragging = true;
      dragNode = node;
      selectedNode = node;
      onNodeClick?.(node);
    }
  }

  function handleMouseMove(e: MouseEvent) {
    if (!canvas) return;
    const rect = canvas.getBoundingClientRect();
    const x = e.clientX - rect.left;
    const y = e.clientY - rect.top;

    if (isDragging && dragNode) {
      dragNode.x = x;
      dragNode.y = y;
      dragNode.vx = 0;
      dragNode.vy = 0;
    } else {
      hoveredNode = getNodeAt(x, y);
      canvas.style.cursor = hoveredNode ? 'pointer' : 'default';
    }
  }

  function handleMouseUp() {
    isDragging = false;
    dragNode = null;
  }

  onMount(() => {
    initializePositions();
    loop();
  });

  onDestroy(() => {
    if (animationFrame) cancelAnimationFrame(animationFrame);
  });
</script>

<div class="graph-container">
  <canvas
    bind:this={canvas}
    {width}
    {height}
    onmousedown={handleMouseDown}
    onmousemove={handleMouseMove}
    onmouseup={handleMouseUp}
    onmouseleave={handleMouseUp}
  ></canvas>

  {#if selectedNode}
    <div class="node-detail">
      <h4>{selectedNode.label}</h4>
      <span class="node-type" style="color: {TYPE_COLORS[selectedNode.type] || '#6b7280'}">
        {selectedNode.type}
      </span>
      {#if selectedNode.description}
        <p>{selectedNode.description}</p>
      {/if}
    </div>
  {/if}

  <div class="legend">
    {#each Object.entries(TYPE_COLORS) as [type, color]}
      <div class="legend-item">
        <span class="legend-dot" style="background: {color}"></span>
        <span>{type}</span>
      </div>
    {/each}
  </div>
</div>

<style>
  .graph-container {
    position: relative;
    background: #f8fafc;
    border-radius: 8px;
    overflow: hidden;
  }

  canvas {
    display: block;
  }

  .node-detail {
    position: absolute;
    top: 12px;
    right: 12px;
    background: white;
    border: 1px solid #e2e8f0;
    border-radius: 8px;
    padding: 12px;
    max-width: 200px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  }

  .node-detail h4 {
    margin: 0 0 4px;
    font-size: 14px;
  }

  .node-type {
    font-size: 12px;
    font-weight: 500;
  }

  .node-detail p {
    margin: 8px 0 0;
    font-size: 13px;
    color: #64748b;
  }

  .legend {
    position: absolute;
    bottom: 12px;
    left: 12px;
    display: flex;
    gap: 12px;
    background: rgba(255, 255, 255, 0.9);
    padding: 6px 10px;
    border-radius: 6px;
    font-size: 11px;
  }

  .legend-item {
    display: flex;
    align-items: center;
    gap: 4px;
  }

  .legend-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
  }
</style>

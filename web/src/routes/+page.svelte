<script lang="ts">
  import { onMount } from 'svelte';
  
  interface HealthStatus {
    server: { status: string; version?: string } | null;
    ai: { status: string; version?: string } | null;
  }

  let health: HealthStatus = $state({
    server: null,
    ai: null
  });

  onMount(async () => {
    // Check server health
    try {
      const serverRes = await fetch('/api/v1/health');
      health.server = await serverRes.json();
    } catch {
      health.server = { status: 'offline' };
    }

    // Check AI sidecar health
    try {
      const aiRes = await fetch('http://localhost:3002/health');
      health.ai = await aiRes.json();
    } catch {
      health.ai = { status: 'offline' };
    }
  });
</script>

<svelte:head>
  <title>CloudNote AI - Home</title>
</svelte:head>

<div class="hero">
  <h1>Welcome to CloudNote AI</h1>
  <p class="tagline">
    A fully open-source, self-hosted collaborative knowledge base with AI capabilities.
  </p>

  <div class="features">
    <div class="feature">
      <h3>Real-time Collaboration</h3>
      <p>Work together with CRDT-based sync powered by Yjs</p>
    </div>
    <div class="feature">
      <h3>Block-based Editor</h3>
      <p>Notion-style editing with rich content blocks</p>
    </div>
    <div class="feature">
      <h3>AI-powered</h3>
      <p>Research agent, task extraction, and knowledge graphs</p>
    </div>
    <div class="feature">
      <h3>Infinite Canvas</h3>
      <p>Visual thinking with shapes, connectors, and freehand drawing</p>
    </div>
  </div>

  <div class="cta">
    <a href="/workspaces" class="btn primary">Get Started</a>
    <a href="/docs" class="btn secondary">Documentation</a>
  </div>
</div>

<div class="status">
  <h2>Service Status</h2>
  <div class="status-grid">
    <div class="status-item">
      <span class="status-label">Main Server</span>
      <span class="status-badge" class:online={health.server?.status === 'healthy'}>
        {health.server?.status ?? 'checking...'}
      </span>
    </div>
    <div class="status-item">
      <span class="status-label">AI Sidecar</span>
      <span class="status-badge" class:online={health.ai?.status === 'healthy'}>
        {health.ai?.status ?? 'checking...'}
      </span>
    </div>
  </div>
</div>

<style>
  .hero {
    text-align: center;
    padding: 3rem 0;
  }

  h1 {
    font-size: 2.5rem;
    margin-bottom: 1rem;
  }

  .tagline {
    font-size: 1.25rem;
    color: var(--color-text-secondary);
    margin-bottom: 3rem;
    max-width: 600px;
    margin-left: auto;
    margin-right: auto;
  }

  .features {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
    gap: 1.5rem;
    margin-bottom: 3rem;
  }

  .feature {
    background: var(--color-bg-secondary);
    padding: 1.5rem;
    border-radius: 8px;
    text-align: left;
  }

  .feature h3 {
    margin-bottom: 0.5rem;
    font-size: 1.125rem;
  }

  .feature p {
    color: var(--color-text-secondary);
    font-size: 0.9rem;
  }

  .cta {
    display: flex;
    gap: 1rem;
    justify-content: center;
  }

  .btn {
    padding: 0.75rem 1.5rem;
    border-radius: 6px;
    font-weight: 500;
    transition: all 0.2s;
  }

  .btn.primary {
    background: var(--color-primary);
    color: white;
  }

  .btn.primary:hover {
    background: var(--color-primary-hover);
    text-decoration: none;
  }

  .btn.secondary {
    background: var(--color-bg-secondary);
    color: var(--color-text);
    border: 1px solid var(--color-border);
  }

  .btn.secondary:hover {
    background: var(--color-border);
    text-decoration: none;
  }

  .status {
    margin-top: 4rem;
    padding-top: 2rem;
    border-top: 1px solid var(--color-border);
  }

  .status h2 {
    font-size: 1.25rem;
    margin-bottom: 1rem;
  }

  .status-grid {
    display: flex;
    gap: 2rem;
  }

  .status-item {
    display: flex;
    align-items: center;
    gap: 0.75rem;
  }

  .status-label {
    font-weight: 500;
  }

  .status-badge {
    padding: 0.25rem 0.75rem;
    border-radius: 9999px;
    font-size: 0.75rem;
    background: var(--color-bg-secondary);
    color: var(--color-text-secondary);
  }

  .status-badge.online {
    background: #10b981;
    color: white;
  }
</style>

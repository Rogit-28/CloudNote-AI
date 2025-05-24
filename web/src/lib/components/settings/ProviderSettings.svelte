<script lang="ts">
  import { onMount } from 'svelte';

  interface Provider {
    name: string;
    display_name: string;
    configured: boolean;
    models: string[];
  }

  interface UsageSummary {
    total_tokens: number;
    total_requests: number;
    by_provider: Record<string, { prompt_tokens: number; completion_tokens: number; total_tokens: number; requests: number }>;
  }

  let providers = $state<Provider[]>([]);
  let usage = $state<UsageSummary | null>(null);
  let isLoading = $state(false);
  let selectedProvider = $state<string>('');
  let selectedModel = $state<string>('');

  async function loadProviders() {
    try {
      const resp = await fetch('/api/v1/ai/providers');
      if (resp.ok) {
        providers = await resp.json();
      }
    } catch (error) {
      console.error('Failed to load providers:', error);
    }
  }

  async function loadUsage() {
    try {
      const resp = await fetch('/api/v1/ai/usage');
      if (resp.ok) {
        usage = await resp.json();
      }
    } catch (error) {
      console.error('Failed to load usage:', error);
    }
  }

  function formatNumber(n: number): string {
    if (n >= 1_000_000) return `${(n / 1_000_000).toFixed(1)}M`;
    if (n >= 1_000) return `${(n / 1_000).toFixed(1)}K`;
    return n.toString();
  }

  onMount(() => {
    loadProviders();
    loadUsage();
  });
</script>

<div class="settings-page">
  <h2>AI Provider Settings</h2>

  <section class="providers-section">
    <h3>LLM Providers</h3>
    <p class="description">
      Configure your AI providers by setting API keys in environment variables.
      CloudNote supports Bring Your Own Key (BYOK) for all providers.
    </p>

    <div class="provider-grid">
      {#each providers as provider}
        <div class="provider-card" class:configured={provider.configured}>
          <div class="provider-header">
            <h4>{provider.display_name}</h4>
            <span class="status-badge" class:active={provider.configured}>
              {provider.configured ? 'Configured' : 'Not configured'}
            </span>
          </div>

          <div class="provider-models">
            <span class="label">Models:</span>
            <div class="model-list">
              {#each provider.models as model}
                <span class="model-tag">{model}</span>
              {/each}
            </div>
          </div>

          <div class="provider-env">
            <span class="label">Environment variable:</span>
            <code>CLOUDNOTE_{provider.name.toUpperCase()}_API_KEY</code>
          </div>
        </div>
      {/each}
    </div>
  </section>

  <section class="usage-section">
    <h3>Usage Statistics</h3>
    {#if usage}
      <div class="usage-overview">
        <div class="usage-stat">
          <span class="stat-value">{formatNumber(usage.total_tokens)}</span>
          <span class="stat-label">Total Tokens</span>
        </div>
        <div class="usage-stat">
          <span class="stat-value">{usage.total_requests}</span>
          <span class="stat-label">Total Requests</span>
        </div>
      </div>

      {#if Object.keys(usage.by_provider).length > 0}
        <table class="usage-table">
          <thead>
            <tr>
              <th>Provider</th>
              <th>Requests</th>
              <th>Prompt Tokens</th>
              <th>Completion Tokens</th>
              <th>Total Tokens</th>
            </tr>
          </thead>
          <tbody>
            {#each Object.entries(usage.by_provider) as [name, stats]}
              <tr>
                <td>{name}</td>
                <td>{stats.requests}</td>
                <td>{formatNumber(stats.prompt_tokens)}</td>
                <td>{formatNumber(stats.completion_tokens)}</td>
                <td>{formatNumber(stats.total_tokens)}</td>
              </tr>
            {/each}
          </tbody>
        </table>
      {:else}
        <p class="no-usage">No usage data yet.</p>
      {/if}
    {/if}
  </section>
</div>

<style>
  .settings-page {
    max-width: 900px;
    margin: 0 auto;
    padding: 32px 24px;
  }

  h2 {
    font-size: 24px;
    font-weight: 700;
    margin: 0 0 24px;
  }

  h3 {
    font-size: 18px;
    font-weight: 600;
    margin: 0 0 8px;
  }

  .description {
    color: var(--text-secondary, #64748b);
    font-size: 14px;
    margin: 0 0 16px;
  }

  .providers-section, .usage-section {
    margin-bottom: 32px;
  }

  .provider-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
    gap: 16px;
  }

  .provider-card {
    border: 1px solid var(--border-color, #e2e8f0);
    border-radius: 8px;
    padding: 16px;
    background: var(--bg-primary, #ffffff);
  }

  .provider-card.configured {
    border-color: var(--accent-color, #3b82f6);
    background: #eff6ff;
  }

  .provider-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 12px;
  }

  .provider-header h4 {
    margin: 0;
    font-size: 16px;
  }

  .status-badge {
    padding: 2px 8px;
    border-radius: 12px;
    font-size: 12px;
    font-weight: 500;
    background: #f1f5f9;
    color: #64748b;
  }

  .status-badge.active {
    background: #dcfce7;
    color: #16a34a;
  }

  .provider-models, .provider-env {
    margin-top: 8px;
  }

  .label {
    font-size: 12px;
    font-weight: 500;
    color: var(--text-secondary, #64748b);
  }

  .model-list {
    display: flex;
    flex-wrap: wrap;
    gap: 4px;
    margin-top: 4px;
  }

  .model-tag {
    padding: 2px 6px;
    border-radius: 3px;
    background: var(--bg-secondary, #f1f5f9);
    font-size: 11px;
    font-family: monospace;
  }

  .provider-env code {
    display: block;
    margin-top: 4px;
    font-size: 12px;
    color: var(--text-primary, #1e293b);
  }

  .usage-overview {
    display: flex;
    gap: 24px;
    margin-bottom: 16px;
  }

  .usage-stat {
    display: flex;
    flex-direction: column;
    padding: 16px;
    border: 1px solid var(--border-color, #e2e8f0);
    border-radius: 8px;
    min-width: 120px;
  }

  .stat-value {
    font-size: 24px;
    font-weight: 700;
  }

  .stat-label {
    font-size: 12px;
    color: var(--text-secondary, #64748b);
  }

  .usage-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 14px;
  }

  .usage-table th,
  .usage-table td {
    padding: 8px 12px;
    text-align: left;
    border-bottom: 1px solid var(--border-color, #e2e8f0);
  }

  .usage-table th {
    font-weight: 600;
    color: var(--text-secondary, #64748b);
    font-size: 12px;
    text-transform: uppercase;
  }

  .no-usage {
    color: var(--text-secondary, #64748b);
    font-style: italic;
  }
</style>

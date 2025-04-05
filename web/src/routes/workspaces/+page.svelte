<svelte:head>
  <title>Workspaces - CloudNote AI</title>
</svelte:head>

<div class="workspaces">
  <div class="header">
    <h1>Workspaces</h1>
    <button class="btn primary">New Workspace</button>
  </div>

  <p class="empty-state">
    No workspaces yet. Create your first workspace to get started.
  </p>
</div>

<style>
  .workspaces {
    padding: 1rem 0;
  }

  .header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 2rem;
  }

  h1 {
    font-size: 1.75rem;
  }

  .btn {
    padding: 0.5rem 1rem;
    border-radius: 6px;
    border: none;
    font-weight: 500;
    transition: all 0.2s;
  }

  .btn.primary {
    background: var(--color-primary);
    color: white;
  }

  .btn.primary:hover {
    background: var(--color-primary-hover);
  }

  .empty-state {
    text-align: center;
    padding: 4rem 2rem;
    color: var(--color-text-secondary);
    background: var(--color-bg-secondary);
    border-radius: 8px;
  }
</style>

<script lang="ts">
  import '../app.css';
  
  let { children } = $props();
</script>

<div class="app">
  <header>
    <nav>
      <a href="/" class="logo">CloudNote AI</a>
      <div class="nav-links">
        <a href="/workspaces">Workspaces</a>
        <a href="/docs">Docs</a>
      </div>
    </nav>
  </header>

  <main>
    {@render children()}
  </main>

  <footer>
    <p>CloudNote AI - FOSS Collaborative Knowledge Base</p>
  </footer>
</div>

<style>
  .app {
    min-height: 100vh;
    display: flex;
    flex-direction: column;
  }

  header {
    border-bottom: 1px solid var(--color-border);
    padding: 1rem 2rem;
  }

  nav {
    display: flex;
    justify-content: space-between;
    align-items: center;
    max-width: 1200px;
    margin: 0 auto;
  }

  .logo {
    font-size: 1.25rem;
    font-weight: 600;
    color: var(--color-text);
  }

  .logo:hover {
    text-decoration: none;
    color: var(--color-primary);
  }

  .nav-links {
    display: flex;
    gap: 1.5rem;
  }

  main {
    flex: 1;
    max-width: 1200px;
    margin: 0 auto;
    padding: 2rem;
    width: 100%;
  }

  footer {
    border-top: 1px solid var(--color-border);
    padding: 1rem 2rem;
    text-align: center;
    color: var(--color-text-secondary);
    font-size: 0.875rem;
  }
</style>

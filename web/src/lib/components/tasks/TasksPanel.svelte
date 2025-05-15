<script lang="ts">
  interface Task {
    id: string;
    title: string;
    description: string;
    priority: 'high' | 'medium' | 'low';
    status: 'open' | 'in_progress' | 'done';
    source_page_id: string;
    due_date: string | null;
    assignee: string | null;
    tags: string[];
  }

  interface Props {
    workspaceId: string;
    pageId?: string;
  }

  let { workspaceId, pageId }: Props = $props();

  let tasks = $state<Task[]>([]);
  let isLoading = $state(false);
  let filter = $state<'all' | 'open' | 'done'>('all');

  let filteredTasks = $derived(
    filter === 'all' ? tasks : tasks.filter((t) => {
      if (filter === 'open') return t.status !== 'done';
      return t.status === 'done';
    })
  );

  let tasksByPriority = $derived({
    high: filteredTasks.filter((t) => t.priority === 'high'),
    medium: filteredTasks.filter((t) => t.priority === 'medium'),
    low: filteredTasks.filter((t) => t.priority === 'low'),
  });

  async function extractTasks() {
    if (!pageId) return;
    isLoading = true;

    try {
      const response = await fetch('/api/v1/ai/agents/tasks', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          blocks: [],  // Will be populated from editor state
          page_id: pageId,
          workspace_id: workspaceId,
          use_llm: true,
        }),
      });

      if (response.ok) {
        const data = await response.json();
        tasks = data.tasks || [];
      }
    } catch (error) {
      console.error('Task extraction failed:', error);
    } finally {
      isLoading = false;
    }
  }

  function toggleTaskStatus(task: Task) {
    const idx = tasks.findIndex((t) => t.id === task.id);
    if (idx >= 0) {
      const updated = { ...tasks[idx] };
      updated.status = updated.status === 'done' ? 'open' : 'done';
      tasks = [...tasks.slice(0, idx), updated, ...tasks.slice(idx + 1)];
    }
  }

  const priorityColors: Record<string, string> = {
    high: '#ef4444',
    medium: '#f59e0b',
    low: '#22c55e',
  };
</script>

<div class="tasks-panel">
  <div class="tasks-header">
    <h3>Tasks</h3>
    <div class="header-actions">
      <select bind:value={filter}>
        <option value="all">All</option>
        <option value="open">Open</option>
        <option value="done">Done</option>
      </select>
      <button class="extract-btn" onclick={extractTasks} disabled={isLoading}>
        {isLoading ? 'Extracting...' : 'Extract Tasks'}
      </button>
    </div>
  </div>

  {#if filteredTasks.length === 0 && !isLoading}
    <div class="empty-state">
      <p>No tasks found.</p>
      <p class="hint">Click "Extract Tasks" to find tasks in the current page.</p>
    </div>
  {/if}

  {#each ['high', 'medium', 'low'] as priority}
    {@const priorityTasks = tasksByPriority[priority as keyof typeof tasksByPriority]}
    {#if priorityTasks.length > 0}
      <div class="priority-group">
        <div class="priority-label" style="color: {priorityColors[priority]}">
          {priority.charAt(0).toUpperCase() + priority.slice(1)} Priority
          <span class="count">({priorityTasks.length})</span>
        </div>
        {#each priorityTasks as task (task.id)}
          <div class="task-item" class:done={task.status === 'done'}>
            <button
              class="task-checkbox"
              onclick={() => toggleTaskStatus(task)}
              aria-label="Toggle task"
            >
              {#if task.status === 'done'}
                <svg width="16" height="16" viewBox="0 0 16 16" fill="currentColor">
                  <path d="M13.854 3.646a.5.5 0 010 .708l-7 7a.5.5 0 01-.708 0l-3.5-3.5a.5.5 0 11.708-.708L6.5 10.293l6.646-6.647a.5.5 0 01.708 0z"/>
                </svg>
              {:else}
                <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor">
                  <rect x="1" y="1" width="14" height="14" rx="3" stroke-width="1.5"/>
                </svg>
              {/if}
            </button>
            <div class="task-content">
              <div class="task-title">{task.title}</div>
              {#if task.description}
                <div class="task-desc">{task.description}</div>
              {/if}
              <div class="task-meta">
                {#if task.due_date}
                  <span class="meta-item">Due: {task.due_date}</span>
                {/if}
                {#if task.assignee}
                  <span class="meta-item">@{task.assignee}</span>
                {/if}
                {#each task.tags as tag}
                  <span class="tag">{tag}</span>
                {/each}
              </div>
            </div>
          </div>
        {/each}
      </div>
    {/if}
  {/each}
</div>

<style>
  .tasks-panel {
    padding: 16px;
    height: 100%;
    overflow-y: auto;
  }

  .tasks-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 16px;
  }

  .tasks-header h3 {
    margin: 0;
    font-size: 16px;
    font-weight: 600;
  }

  .header-actions {
    display: flex;
    gap: 8px;
    align-items: center;
  }

  .header-actions select {
    padding: 4px 8px;
    border: 1px solid var(--border-color, #e2e8f0);
    border-radius: 4px;
    font-size: 13px;
  }

  .extract-btn {
    padding: 6px 12px;
    border: none;
    border-radius: 6px;
    background: var(--accent-color, #3b82f6);
    color: white;
    font-size: 13px;
    cursor: pointer;
  }

  .extract-btn:disabled {
    opacity: 0.6;
  }

  .empty-state {
    text-align: center;
    padding: 40px 20px;
    color: var(--text-secondary, #64748b);
  }

  .empty-state .hint {
    font-size: 13px;
    opacity: 0.7;
  }

  .priority-group {
    margin-bottom: 16px;
  }

  .priority-label {
    font-size: 12px;
    font-weight: 600;
    text-transform: uppercase;
    margin-bottom: 8px;
  }

  .count {
    font-weight: 400;
    opacity: 0.7;
  }

  .task-item {
    display: flex;
    gap: 10px;
    padding: 8px;
    border-radius: 6px;
    margin-bottom: 4px;
    transition: background 0.15s;
  }

  .task-item:hover {
    background: var(--bg-hover, #f8fafc);
  }

  .task-item.done {
    opacity: 0.6;
  }

  .task-item.done .task-title {
    text-decoration: line-through;
  }

  .task-checkbox {
    flex-shrink: 0;
    width: 20px;
    height: 20px;
    display: flex;
    align-items: center;
    justify-content: center;
    border: none;
    background: transparent;
    color: var(--text-secondary, #64748b);
    cursor: pointer;
    padding: 0;
  }

  .task-content {
    flex: 1;
    min-width: 0;
  }

  .task-title {
    font-size: 14px;
    line-height: 1.4;
  }

  .task-desc {
    font-size: 12px;
    color: var(--text-secondary, #64748b);
    margin-top: 2px;
  }

  .task-meta {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    margin-top: 4px;
    font-size: 11px;
  }

  .meta-item {
    color: var(--text-secondary, #64748b);
  }

  .tag {
    padding: 1px 6px;
    border-radius: 3px;
    background: var(--bg-secondary, #f1f5f9);
    color: var(--text-secondary, #64748b);
  }
</style>

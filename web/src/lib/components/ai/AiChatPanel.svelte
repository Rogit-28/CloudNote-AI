<script lang="ts">
  import { onMount } from 'svelte';

  interface Message {
    id: string;
    role: 'user' | 'assistant' | 'system';
    content: string;
    sources?: Array<{ page_id: string; text: string }>;
    timestamp: Date;
  }

  interface Props {
    workspaceId: string;
    isOpen?: boolean;
    onclose?: () => void;
  }

  let { workspaceId, isOpen = $bindable(false), onclose }: Props = $props();

  let messages = $state<Message[]>([]);
  let inputText = $state('');
  let isLoading = $state(false);
  let useRag = $state(true);
  let selectedProvider = $state<string | null>(null);
  let messagesContainer = $state<HTMLDivElement | null>(null);

  function generateId(): string {
    return Math.random().toString(36).substring(2, 12);
  }

  function scrollToBottom() {
    if (messagesContainer) {
      messagesContainer.scrollTop = messagesContainer.scrollHeight;
    }
  }

  async function sendMessage() {
    const text = inputText.trim();
    if (!text || isLoading) return;

    const userMessage: Message = {
      id: generateId(),
      role: 'user',
      content: text,
      timestamp: new Date(),
    };

    messages = [...messages, userMessage];
    inputText = '';
    isLoading = true;

    try {
      const response = await fetch('/api/v1/ai/chat/completions', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          messages: messages.map((m) => ({ role: m.role, content: m.content })),
          workspace_id: workspaceId,
          use_rag: useRag,
          provider: selectedProvider,
          stream: true,
        }),
      });

      if (!response.ok) {
        throw new Error(`Chat request failed: ${response.statusText}`);
      }

      // Handle SSE streaming
      const reader = response.body?.getReader();
      const decoder = new TextDecoder();

      const assistantMessage: Message = {
        id: generateId(),
        role: 'assistant',
        content: '',
        timestamp: new Date(),
      };
      messages = [...messages, assistantMessage];

      if (reader) {
        let buffer = '';
        while (true) {
          const { done, value } = await reader.read();
          if (done) break;

          buffer += decoder.decode(value, { stream: true });
          const lines = buffer.split('\n');
          buffer = lines.pop() || '';

          for (const line of lines) {
            if (line.startsWith('data: ')) {
              try {
                const data = JSON.parse(line.slice(6));
                if (data.content) {
                  assistantMessage.content += data.content;
                  messages = [...messages.slice(0, -1), { ...assistantMessage }];
                  scrollToBottom();
                }
              } catch {
                // Skip malformed JSON
              }
            }
          }
        }
      }
    } catch (error) {
      const errorMessage: Message = {
        id: generateId(),
        role: 'assistant',
        content: `Error: ${error instanceof Error ? error.message : 'Unknown error'}`,
        timestamp: new Date(),
      };
      messages = [...messages, errorMessage];
    } finally {
      isLoading = false;
      scrollToBottom();
    }
  }

  function handleKeydown(event: KeyboardEvent) {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault();
      sendMessage();
    }
  }

  function clearChat() {
    messages = [];
  }
</script>

{#if isOpen}
  <div class="ai-chat-panel">
    <div class="chat-header">
      <h3>AI Assistant</h3>
      <div class="header-actions">
        <label class="rag-toggle">
          <input type="checkbox" bind:checked={useRag} />
          <span>Use workspace context</span>
        </label>
        <button class="btn-icon" onclick={clearChat} title="Clear chat">
          <svg width="16" height="16" viewBox="0 0 16 16" fill="currentColor">
            <path d="M5.5 5.5A.5.5 0 016 6v6a.5.5 0 01-1 0V6a.5.5 0 01.5-.5zm2.5 0a.5.5 0 01.5.5v6a.5.5 0 01-1 0V6a.5.5 0 01.5-.5zm3 .5a.5.5 0 00-1 0v6a.5.5 0 001 0V6z"/>
            <path fill-rule="evenodd" d="M14.5 3a1 1 0 01-1 1H13v9a2 2 0 01-2 2H5a2 2 0 01-2-2V4h-.5a1 1 0 01-1-1V2a1 1 0 011-1H6a1 1 0 011-1h2a1 1 0 011 1h3.5a1 1 0 011 1v1z"/>
          </svg>
        </button>
        <button class="btn-icon" onclick={() => { isOpen = false; onclose?.(); }} title="Close">
          <svg width="16" height="16" viewBox="0 0 16 16" fill="currentColor">
            <path d="M4.646 4.646a.5.5 0 01.708 0L8 7.293l2.646-2.647a.5.5 0 01.708.708L8.707 8l2.647 2.646a.5.5 0 01-.708.708L8 8.707l-2.646 2.647a.5.5 0 01-.708-.708L7.293 8 4.646 5.354a.5.5 0 010-.708z"/>
          </svg>
        </button>
      </div>
    </div>

    <div class="chat-messages" bind:this={messagesContainer}>
      {#if messages.length === 0}
        <div class="empty-state">
          <p>Ask me anything about your workspace.</p>
          <p class="hint">I can search your notes, answer questions, and help with research.</p>
        </div>
      {/if}

      {#each messages as message (message.id)}
        <div class="message message-{message.role}">
          <div class="message-avatar">
            {#if message.role === 'user'}
              <span>You</span>
            {:else}
              <span>AI</span>
            {/if}
          </div>
          <div class="message-content">
            {@html message.content}
          </div>
          {#if message.sources && message.sources.length > 0}
            <div class="message-sources">
              <span class="sources-label">Sources:</span>
              {#each message.sources as source}
                <a href="/page/{source.page_id}" class="source-link">{source.page_id}</a>
              {/each}
            </div>
          {/if}
        </div>
      {/each}

      {#if isLoading}
        <div class="message message-assistant loading">
          <div class="message-avatar"><span>AI</span></div>
          <div class="typing-indicator">
            <span></span><span></span><span></span>
          </div>
        </div>
      {/if}
    </div>

    <div class="chat-input">
      <textarea
        bind:value={inputText}
        onkeydown={handleKeydown}
        placeholder="Ask about your workspace..."
        rows="2"
        disabled={isLoading}
      ></textarea>
      <button
        class="send-btn"
        onclick={sendMessage}
        disabled={isLoading || !inputText.trim()}
      >
        <svg width="20" height="20" viewBox="0 0 20 20" fill="currentColor">
          <path d="M10.894 2.553a1 1 0 00-1.788 0l-7 14a1 1 0 001.169 1.409l5-1.429A1 1 0 009 15.571V11a1 1 0 112 0v4.571a1 1 0 00.725.962l5 1.428a1 1 0 001.17-1.408l-7-14z"/>
        </svg>
      </button>
    </div>
  </div>
{/if}

<style>
  .ai-chat-panel {
    display: flex;
    flex-direction: column;
    width: 380px;
    height: 100%;
    border-left: 1px solid var(--border-color, #e2e8f0);
    background: var(--bg-primary, #ffffff);
  }

  .chat-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 12px 16px;
    border-bottom: 1px solid var(--border-color, #e2e8f0);
  }

  .chat-header h3 {
    margin: 0;
    font-size: 14px;
    font-weight: 600;
  }

  .header-actions {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .rag-toggle {
    display: flex;
    align-items: center;
    gap: 4px;
    font-size: 12px;
    color: var(--text-secondary, #64748b);
    cursor: pointer;
  }

  .rag-toggle input {
    width: 14px;
    height: 14px;
  }

  .btn-icon {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 28px;
    height: 28px;
    border: none;
    border-radius: 4px;
    background: transparent;
    color: var(--text-secondary, #64748b);
    cursor: pointer;
  }

  .btn-icon:hover {
    background: var(--bg-hover, #f1f5f9);
  }

  .chat-messages {
    flex: 1;
    overflow-y: auto;
    padding: 16px;
  }

  .empty-state {
    text-align: center;
    padding: 40px 20px;
    color: var(--text-secondary, #64748b);
  }

  .empty-state p {
    margin: 0 0 8px;
  }

  .empty-state .hint {
    font-size: 13px;
    opacity: 0.7;
  }

  .message {
    display: flex;
    flex-direction: column;
    gap: 4px;
    margin-bottom: 16px;
  }

  .message-avatar {
    font-size: 11px;
    font-weight: 600;
    text-transform: uppercase;
    color: var(--text-secondary, #64748b);
  }

  .message-user .message-avatar {
    color: var(--accent-color, #3b82f6);
  }

  .message-content {
    font-size: 14px;
    line-height: 1.5;
    white-space: pre-wrap;
    word-break: break-word;
  }

  .message-sources {
    display: flex;
    flex-wrap: wrap;
    gap: 4px;
    margin-top: 4px;
    font-size: 12px;
  }

  .sources-label {
    color: var(--text-secondary, #64748b);
  }

  .source-link {
    color: var(--accent-color, #3b82f6);
    text-decoration: none;
  }

  .source-link:hover {
    text-decoration: underline;
  }

  .typing-indicator {
    display: flex;
    gap: 4px;
    padding: 8px 0;
  }

  .typing-indicator span {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: var(--text-secondary, #64748b);
    animation: typing 1.2s infinite;
  }

  .typing-indicator span:nth-child(2) { animation-delay: 0.2s; }
  .typing-indicator span:nth-child(3) { animation-delay: 0.4s; }

  @keyframes typing {
    0%, 60%, 100% { opacity: 0.3; transform: scale(0.8); }
    30% { opacity: 1; transform: scale(1); }
  }

  .chat-input {
    display: flex;
    align-items: flex-end;
    gap: 8px;
    padding: 12px 16px;
    border-top: 1px solid var(--border-color, #e2e8f0);
  }

  .chat-input textarea {
    flex: 1;
    resize: none;
    border: 1px solid var(--border-color, #e2e8f0);
    border-radius: 8px;
    padding: 8px 12px;
    font-size: 14px;
    font-family: inherit;
    background: var(--bg-secondary, #f8fafc);
    outline: none;
  }

  .chat-input textarea:focus {
    border-color: var(--accent-color, #3b82f6);
  }

  .send-btn {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 36px;
    height: 36px;
    border: none;
    border-radius: 8px;
    background: var(--accent-color, #3b82f6);
    color: white;
    cursor: pointer;
    flex-shrink: 0;
  }

  .send-btn:hover:not(:disabled) {
    opacity: 0.9;
  }

  .send-btn:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }
</style>

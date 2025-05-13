/**
 * AI API client for the CloudNote frontend.
 */

const API_BASE = '/api/v1/ai';

export interface ChatMessage {
  role: 'user' | 'assistant' | 'system';
  content: string;
}

export interface ChatOptions {
  provider?: string;
  model?: string;
  temperature?: number;
  maxTokens?: number;
  stream?: boolean;
  workspaceId?: string;
  useRag?: boolean;
}

export interface ProviderInfo {
  name: string;
  display_name: string;
  configured: boolean;
  models: string[];
}

export interface SearchResult {
  document_id: string;
  chunk_id: string;
  score: number;
  text: string;
}

/**
 * Send a chat completion request.
 */
export async function chatCompletion(
  messages: ChatMessage[],
  options: ChatOptions = {},
): Promise<Response> {
  return fetch(`${API_BASE}/chat/completions`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      messages,
      provider: options.provider,
      model: options.model,
      temperature: options.temperature ?? 0.7,
      max_tokens: options.maxTokens ?? 2048,
      stream: options.stream ?? false,
      workspace_id: options.workspaceId,
      use_rag: options.useRag ?? false,
    }),
  });
}

/**
 * Get available LLM providers.
 */
export async function getProviders(): Promise<ProviderInfo[]> {
  const response = await fetch(`${API_BASE}/providers`);
  if (!response.ok) throw new Error('Failed to fetch providers');
  return response.json();
}

/**
 * Search workspace content semantically.
 */
export async function semanticSearch(
  query: string,
  workspaceId: string,
  limit: number = 10,
): Promise<SearchResult[]> {
  const response = await fetch(`${API_BASE}/search`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ query, workspace_id: workspaceId, limit }),
  });
  if (!response.ok) throw new Error('Search failed');
  const data = await response.json();
  return data.results;
}

/**
 * Run the research agent.
 */
export async function runResearch(
  question: string,
  workspaceId: string,
  options: { provider?: string; model?: string; maxSteps?: number } = {},
): Promise<{
  answer: string;
  sources: Array<{ page_id: string; text: string }>;
}> {
  const response = await fetch(`${API_BASE}/agents/research`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      question,
      workspace_id: workspaceId,
      provider: options.provider,
      model: options.model,
      max_steps: options.maxSteps ?? 3,
    }),
  });
  if (!response.ok) throw new Error('Research failed');
  return response.json();
}

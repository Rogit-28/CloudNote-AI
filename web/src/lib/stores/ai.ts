/**
 * AI panel state management.
 */

interface AiState {
  isPanelOpen: boolean;
  activeTab: 'chat' | 'search';
  selectedProvider: string | null;
  selectedModel: string | null;
}

let state = $state<AiState>({
  isPanelOpen: false,
  activeTab: 'chat',
  selectedProvider: null,
  selectedModel: null,
});

export function getAiState() {
  return state;
}

export function toggleAiPanel() {
  state.isPanelOpen = !state.isPanelOpen;
}

export function openAiPanel(tab: 'chat' | 'search' = 'chat') {
  state.isPanelOpen = true;
  state.activeTab = tab;
}

export function closeAiPanel() {
  state.isPanelOpen = false;
}

export function setAiProvider(provider: string, model?: string) {
  state.selectedProvider = provider;
  if (model) {
    state.selectedModel = model;
  }
}

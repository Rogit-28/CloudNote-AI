/**
 * AwarenessManager — wraps y-protocols awareness for cursor/presence tracking.
 *
 * Tracks the local user's cursor and selection, broadcasts changes over the
 * WebSocket, and exposes remote peer states reactively.
 */

import * as Y from 'yjs';
import { Awareness } from 'y-protocols/awareness';

export interface CursorPosition {
  blockIndex: number;
  offset: number;
}

export interface SelectionRange {
  anchor: CursorPosition;
  head: CursorPosition;
}

export interface UserInfo {
  userId: string;
  name: string;
  color: { light: string; dark: string };
}

export interface PeerState {
  clientId: number;
  user: UserInfo;
  cursor: CursorPosition | null;
  selection: SelectionRange | null;
}

/** Palette of colours assigned round-robin to new peers. */
const PEER_COLORS: Array<{ light: string; dark: string }> = [
  { light: '#fbbf24', dark: '#d97706' },
  { light: '#34d399', dark: '#059669' },
  { light: '#60a5fa', dark: '#2563eb' },
  { light: '#f472b6', dark: '#db2777' },
  { light: '#a78bfa', dark: '#7c3aed' },
  { light: '#fb923c', dark: '#ea580c' },
];

let colorIndex = 0;
function nextColor(): { light: string; dark: string } {
  return PEER_COLORS[colorIndex++ % PEER_COLORS.length];
}

export class AwarenessManager {
  readonly awareness: Awareness;
  private localUser: UserInfo;
  private changeListeners: Array<() => void> = [];

  constructor(doc: Y.Doc, localUser: UserInfo) {
    this.awareness = new Awareness(doc);
    this.localUser = localUser;

    // Set initial local state.
    this.awareness.setLocalState({
      user: { ...localUser, color: nextColor() },
      cursor: null,
      selection: null,
    });

    // Forward awareness changes to registered listeners.
    this.awareness.on('change', () => {
      this.changeListeners.forEach((fn) => fn());
    });
  }

  /** Update the local user's cursor position. */
  setCursor(cursor: CursorPosition | null): void {
    const current = this.awareness.getLocalState() ?? {};
    this.awareness.setLocalState({ ...current, cursor });
  }

  /** Update the local user's selection range. */
  setSelection(selection: SelectionRange | null): void {
    const current = this.awareness.getLocalState() ?? {};
    this.awareness.setLocalState({ ...current, selection });
  }

  /** Return the awareness states of all remote peers (excludes local client). */
  getPeers(): PeerState[] {
    const localId = this.awareness.clientID;
    const peers: PeerState[] = [];
    this.awareness.getStates().forEach((state, clientId) => {
      if (clientId === localId) return;
      if (!state || !state.user) return;
      peers.push({
        clientId,
        user: state.user as UserInfo,
        cursor: (state.cursor as CursorPosition) ?? null,
        selection: (state.selection as SelectionRange) ?? null,
      });
    });
    return peers;
  }

  /** Register a callback invoked whenever awareness state changes. */
  onChange(fn: () => void): () => void {
    this.changeListeners.push(fn);
    return () => {
      this.changeListeners = this.changeListeners.filter((f) => f !== fn);
    };
  }

  /** Clean up — destroy the awareness instance on disconnect. */
  destroy(): void {
    this.awareness.destroy();
  }
}

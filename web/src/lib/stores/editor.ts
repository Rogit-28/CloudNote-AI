/**
 * Centralized editor state store using Svelte 5 $state runes.
 *
 * Manages blocks, selection, focused block, and undo/redo stack.
 * All mutations that touch the Yjs document go through this store so that
 * the undo stack stays consistent.
 */

import * as Y from 'yjs';

// ---------------------------------------------------------------------------
// Types
// ---------------------------------------------------------------------------

export interface BlockData {
  type: string;
  content: string;
  [key: string]: unknown;
}

interface HistoryEntry {
  snapshot: BlockData[];
  focusedIndex: number;
}

// ---------------------------------------------------------------------------
// Internal helpers
// ---------------------------------------------------------------------------

function snapshotBlocks(blocks: Y.Array<Y.Map<unknown>>): BlockData[] {
  const out: BlockData[] = [];
  for (let i = 0; i < blocks.length; i++) {
    const b = blocks.get(i);
    const entry: BlockData = { type: 'paragraph', content: '' };
    b.forEach((v, k) => { (entry as Record<string, unknown>)[k] = v; });
    out.push(entry);
  }
  return out;
}

function applySnapshot(
  snapshot: BlockData[],
  blocks: Y.Array<Y.Map<unknown>>
): void {
  blocks.doc?.transact(() => {
    blocks.delete(0, blocks.length);
    const maps = snapshot.map((data) => {
      const m = new Y.Map<unknown>();
      Object.entries(data).forEach(([k, v]) => m.set(k, v));
      return m;
    });
    blocks.insert(0, maps);
  });
}

function makeBlock(type: string, defaults: Record<string, unknown> = {}): Y.Map<unknown> {
  const m = new Y.Map<unknown>();
  m.set('type', type);
  m.set('content', '');
  Object.entries(defaults).forEach(([k, v]) => m.set(k, v));
  return m;
}

// ---------------------------------------------------------------------------
// Store
// ---------------------------------------------------------------------------

function createEditorStore() {
  let focusedIndex = $state(-1);
  let clipboard = $state<BlockData | null>(null);

  // Undo/redo stacks — each entry is a full blocks snapshot.
  let undoStack = $state<HistoryEntry[]>([]);
  let redoStack = $state<HistoryEntry[]>([]);

  // Maximum history depth.
  const MAX_HISTORY = 100;

  function pushHistory(blocks: Y.Array<Y.Map<unknown>>) {
    undoStack = [
      ...undoStack.slice(-MAX_HISTORY + 1),
      { snapshot: snapshotBlocks(blocks), focusedIndex },
    ];
    redoStack = [];
  }

  return {
    get focusedIndex() { return focusedIndex; },
    get clipboard() { return clipboard; },
    get canUndo() { return undoStack.length > 0; },
    get canRedo() { return redoStack.length > 0; },

    setFocused(index: number) {
      focusedIndex = index;
    },

    /** Add a new paragraph block at the end of the document. */
    addBlock(blocks: Y.Array<Y.Map<unknown>>, type = 'paragraph') {
      pushHistory(blocks);
      blocks.push([makeBlock(type)]);
      focusedIndex = blocks.length - 1;
    },

    /** Add a new paragraph block after `index`. */
    addBlockAfter(index: number, blocks: Y.Array<Y.Map<unknown>>, type = 'paragraph') {
      pushHistory(blocks);
      const newBlock = makeBlock(type);
      blocks.insert(index + 1, [newBlock]);
      focusedIndex = index + 1;
    },

    /** Remove block at `index`. Focus moves to the block above. */
    removeBlock(index: number, blocks: Y.Array<Y.Map<unknown>>) {
      if (blocks.length <= 1) return;
      pushHistory(blocks);
      blocks.delete(index, 1);
      focusedIndex = Math.max(0, index - 1);
    },

    /** Move block from `fromIndex` to `toIndex`. */
    moveBlock(fromIndex: number, toIndex: number, blocks: Y.Array<Y.Map<unknown>>) {
      if (fromIndex === toIndex) return;
      if (fromIndex < 0 || fromIndex >= blocks.length) return;
      if (toIndex < 0 || toIndex >= blocks.length) return;
      pushHistory(blocks);

      const src = blocks.get(fromIndex);
      const snap: Record<string, unknown> = {};
      src.forEach((v, k) => { snap[k] = v; });

      blocks.doc?.transact(() => {
        blocks.delete(fromIndex, 1);
        const adjusted = fromIndex < toIndex ? toIndex - 1 : toIndex;
        const m = new Y.Map<unknown>();
        Object.entries(snap).forEach(([k, v]) => m.set(k, v));
        blocks.insert(adjusted, [m]);
      });

      focusedIndex = toIndex;
    },

    /** Update properties of the block at `index`. */
    updateBlock(index: number, data: Partial<BlockData>) {
      // Lightweight update — does NOT push history (too frequent).
      // The block's Y.Map is mutated directly by the component for CRDT sync.
      // This method is here for non-CRDT metadata updates.
      _ = data; // kept for API symmetry
    },

    /**
     * Convert block at `index` to a different type (e.g. from slash command).
     * Clears content and applies `defaults`.
     */
    convertBlock(
      index: number,
      blockType: string,
      defaults: Record<string, unknown>,
      blocks: Y.Array<Y.Map<unknown>>
    ) {
      pushHistory(blocks);
      const block = blocks.get(index);
      block.doc?.transact(() => {
        block.set('type', blockType);
        block.set('content', '');
        Object.entries(defaults).forEach(([k, v]) => block.set(k, v));
      });
      focusedIndex = index;
    },

    /** Copy block at `index` to the internal clipboard. */
    copyBlock(index: number, blocks: Y.Array<Y.Map<unknown>>) {
      const b = blocks.get(index);
      const data: BlockData = { type: 'paragraph', content: '' };
      b.forEach((v, k) => { (data as Record<string, unknown>)[k] = v; });
      clipboard = data;
    },

    /** Paste the clipboard block after `index`. */
    pasteBlock(index: number, blocks: Y.Array<Y.Map<unknown>>) {
      if (!clipboard) return;
      pushHistory(blocks);
      const m = new Y.Map<unknown>();
      Object.entries(clipboard).forEach(([k, v]) => m.set(k, v));
      blocks.insert(index + 1, [m]);
      focusedIndex = index + 1;
    },

    /** Undo the last operation. */
    undo(blocks: Y.Array<Y.Map<unknown>>) {
      const entry = undoStack.pop();
      if (!entry) return;
      undoStack = [...undoStack];
      redoStack = [
        ...redoStack,
        { snapshot: snapshotBlocks(blocks), focusedIndex },
      ];
      applySnapshot(entry.snapshot, blocks);
      focusedIndex = entry.focusedIndex;
    },

    /** Redo the last undone operation. */
    redo(blocks: Y.Array<Y.Map<unknown>>) {
      const entry = redoStack.pop();
      if (!entry) return;
      redoStack = [...redoStack];
      undoStack = [
        ...undoStack,
        { snapshot: snapshotBlocks(blocks), focusedIndex },
      ];
      applySnapshot(entry.snapshot, blocks);
      focusedIndex = entry.focusedIndex;
    },
  };
}

// Singleton store instance — shared across the editor component tree.
export const editorStore = createEditorStore();

// Suppress unused variable lint for the noop in updateBlock.
declare const _: unknown;

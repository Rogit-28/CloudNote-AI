/**
 * Drag-and-drop utilities for block reordering.
 *
 * Uses the native HTML5 drag API.  The dragged block's index is transferred
 * via `dataTransfer`.  On drop, a Yjs transaction atomically moves the block.
 */

import * as Y from 'yjs';

const DRAG_MIME = 'application/cloudnote-block-index';

let dropIndicatorEl: HTMLElement | null = null;

/** Called on the dragged block's dragstart event. */
export function onDragStart(e: DragEvent, index: number): void {
  if (!e.dataTransfer) return;
  e.dataTransfer.setData(DRAG_MIME, String(index));
  e.dataTransfer.effectAllowed = 'move';
  // Show a subtle drag ghost.
  const target = e.currentTarget as HTMLElement;
  target.style.opacity = '0.4';
}

/** Called on potential drop targets during dragover. */
export function onDragOver(e: DragEvent, _index: number): void {
  e.preventDefault();
  if (e.dataTransfer) {
    e.dataTransfer.dropEffect = 'move';
  }
}

/** Called when the dragged block is dropped on a target block. */
export function onDrop(e: DragEvent, targetIndex: number, blocks: Y.Array<Y.Map<unknown>>): void {
  e.preventDefault();
  if (!e.dataTransfer) return;

  const fromStr = e.dataTransfer.getData(DRAG_MIME);
  if (!fromStr) return;
  const fromIndex = parseInt(fromStr, 10);

  if (isNaN(fromIndex) || fromIndex === targetIndex) return;
  if (fromIndex < 0 || fromIndex >= blocks.length) return;
  if (targetIndex < 0 || targetIndex >= blocks.length) return;

  // Clone the block data before removing it.
  const movingBlock = blocks.get(fromIndex);
  const blockSnapshot: Record<string, unknown> = {};
  movingBlock.forEach((value, key) => {
    blockSnapshot[key] = value;
  });

  // Perform the move in a single Yjs transaction.
  blocks.doc!.transact(() => {
    blocks.delete(fromIndex, 1);
    const adjustedTarget = fromIndex < targetIndex ? targetIndex - 1 : targetIndex;
    const newBlock = new Y.Map<unknown>();
    Object.entries(blockSnapshot).forEach(([k, v]) => newBlock.set(k, v));
    blocks.insert(adjustedTarget, [newBlock]);
  });

  // Restore opacity on the drag source element.
  const target = e.currentTarget as HTMLElement;
  if (target) target.style.opacity = '';
}

/** Clear any lingering drop indicator styling. */
export function clearDropIndicator(): void {
  if (dropIndicatorEl) {
    dropIndicatorEl.style.borderTop = '';
    dropIndicatorEl = null;
  }
  // Restore opacity on all block wrappers in case dragend fired late.
  document.querySelectorAll<HTMLElement>('.block-wrapper').forEach((el) => {
    el.style.opacity = '';
  });
}

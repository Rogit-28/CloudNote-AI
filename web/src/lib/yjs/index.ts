/**
 * YjsManager — wraps a Y.Doc and exposes helpers for the block-based editor.
 */

import * as Y from 'yjs';

export interface YjsBlockData {
  id: string;
  type: string;
  content: string;
  meta?: Record<string, unknown>;
}

export class YjsManager {
  readonly doc: Y.Doc;
  readonly blocks: Y.Array<Y.Map<unknown>>;

  constructor() {
    this.doc = new Y.Doc();
    this.blocks = this.doc.getArray<Y.Map<unknown>>('blocks');
  }

  /** Destroy the underlying Y.Doc. */
  destroy(): void {
    this.doc.destroy();
  }

  /** Get the current block list as plain objects. */
  getBlocks(): YjsBlockData[] {
    return this.blocks.toArray().map((ymap) => ({
      id: (ymap.get('id') as string) ?? crypto.randomUUID(),
      type: (ymap.get('type') as string) ?? 'paragraph',
      content: (ymap.get('content') as string) ?? '',
      meta: (ymap.get('meta') as Record<string, unknown>) ?? undefined,
    }));
  }

  /** Replace the entire block array with a new list. */
  setBlocks(blocks: YjsBlockData[]): void {
    this.doc.transact(() => {
      this.blocks.delete(0, this.blocks.length);
      for (const block of blocks) {
        const ymap = new Y.Map<unknown>();
        ymap.set('id', block.id);
        ymap.set('type', block.type);
        ymap.set('content', block.content);
        if (block.meta) ymap.set('meta', block.meta);
        this.blocks.push([ymap]);
      }
    });
  }

  /** Insert a single block at the given index. */
  insertBlock(index: number, block: YjsBlockData): void {
    this.doc.transact(() => {
      const ymap = new Y.Map<unknown>();
      ymap.set('id', block.id);
      ymap.set('type', block.type);
      ymap.set('content', block.content);
      if (block.meta) ymap.set('meta', block.meta);
      this.blocks.insert(index, [ymap]);
    });
  }

  /** Delete the block at the given index. */
  deleteBlock(index: number): void {
    if (index >= 0 && index < this.blocks.length) {
      this.blocks.delete(index, 1);
    }
  }

  /** Update a single field of a block at the given index. */
  updateBlockField(index: number, field: string, value: unknown): void {
    const ymap = this.blocks.get(index);
    if (ymap) {
      ymap.set(field, value);
    }
  }

  /** Observe changes to the block array. */
  observe(callback: () => void): void {
    this.blocks.observeDeep(callback);
  }

  /** Remove an observer. */
  unobserve(callback: () => void): void {
    this.blocks.unobserveDeep(callback);
  }
}

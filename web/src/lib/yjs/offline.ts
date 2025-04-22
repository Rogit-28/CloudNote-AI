/**
 * Offline update queue for Yjs documents.
 *
 * When the WebSocket connection drops, outgoing CRDT updates are stored in
 * IndexedDB under the key `cloudnote_offline_{docId}`.  On reconnect the
 * queue is replayed in order and then cleared.
 */

import * as Y from 'yjs';

const DB_NAME = 'cloudnote_offline';
const STORE_NAME = 'updates';
const DB_VERSION = 1;

function openDb(): Promise<IDBDatabase> {
  return new Promise((resolve, reject) => {
    const req = indexedDB.open(DB_NAME, DB_VERSION);
    req.onupgradeneeded = (e) => {
      const db = (e.target as IDBOpenDBRequest).result;
      if (!db.objectStoreNames.contains(STORE_NAME)) {
        db.createObjectStore(STORE_NAME, { autoIncrement: true });
      }
    };
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => reject(req.error);
  });
}

function withStore<T>(
  db: IDBDatabase,
  mode: IDBTransactionMode,
  fn: (store: IDBObjectStore) => IDBRequest<T>
): Promise<T> {
  return new Promise((resolve, reject) => {
    const tx = db.transaction(STORE_NAME, mode);
    const store = tx.objectStore(STORE_NAME);
    const req = fn(store);
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => reject(req.error);
  });
}

/**
 * Manages a per-document offline update queue backed by IndexedDB.
 */
export class OfflineQueue {
  private docId: string;
  private db: IDBDatabase | null = null;
  private storeKey: string;

  constructor(docId: string) {
    this.docId = docId;
    this.storeKey = `cloudnote_offline_${docId}`;
  }

  /** Open (or create) the IndexedDB database. */
  async init(): Promise<void> {
    this.db = await openDb();
  }

  /** Enqueue a binary update to be replayed on reconnect. */
  async enqueue(update: Uint8Array): Promise<void> {
    if (!this.db) return;
    const keyed = { docId: this.docId, update: Array.from(update), ts: Date.now() };
    await withStore(this.db, 'readwrite', (store) => store.add(keyed));
  }

  /**
   * Load all pending updates for this document, in insertion order.
   */
  async loadAll(): Promise<Uint8Array[]> {
    if (!this.db) return [];
    return new Promise((resolve, reject) => {
      const tx = this.db!.transaction(STORE_NAME, 'readonly');
      const store = tx.objectStore(STORE_NAME);
      const req = store.getAll();
      req.onsuccess = () => {
        const rows = (req.result as Array<{ docId: string; update: number[]; ts: number }>);
        const updates = rows
          .filter((r) => r.docId === this.docId)
          .map((r) => new Uint8Array(r.update));
        resolve(updates);
      };
      req.onerror = () => reject(req.error);
    });
  }

  /** Clear all queued updates for this document after successful replay. */
  async clear(): Promise<void> {
    if (!this.db) return;
    return new Promise((resolve, reject) => {
      const tx = this.db!.transaction(STORE_NAME, 'readwrite');
      const store = tx.objectStore(STORE_NAME);
      const req = store.openCursor();
      req.onsuccess = (e) => {
        const cursor = (e.target as IDBRequest<IDBCursorWithValue>).result;
        if (cursor) {
          const row = cursor.value as { docId: string };
          if (row.docId === this.docId) {
            cursor.delete();
          }
          cursor.continue();
        } else {
          resolve();
        }
      };
      req.onerror = () => reject(req.error);
    });
  }

  /**
   * Replay all queued updates through `applyFn`, then clear the queue.
   * `applyFn` should apply the update to the Yjs doc AND send it to the server.
   */
  async replay(applyFn: (update: Uint8Array) => void): Promise<void> {
    const updates = await this.loadAll();
    for (const update of updates) {
      applyFn(update);
    }
    await this.clear();
  }
}

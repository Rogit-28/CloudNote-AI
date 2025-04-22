/**
 * Yjs integration entry point.
 *
 * Creates a Y.Doc, connects via y-websocket, integrates the OfflineQueue for
 * resilience, and exposes an AwarenessManager for cursor sharing.
 */

import * as Y from 'yjs';
import { WebsocketProvider } from 'y-websocket';
import { OfflineQueue } from './offline';
import { AwarenessManager, type UserInfo } from './awareness';

export interface YjsSession {
  doc: Y.Doc;
  provider: WebsocketProvider;
  awareness: AwarenessManager;
  blocks: Y.Array<Y.Map<unknown>>;
  destroy: () => void;
}

/**
 * Initialise a collaborative Yjs session for the given document.
 *
 * @param docId    Unique document identifier (used as room name and DB key).
 * @param wsUrl    Base WebSocket server URL, e.g. `ws://localhost:3001`.
 * @param user     Local user information for presence display.
 */
export async function createYjsSession(
  docId: string,
  wsUrl: string,
  user: UserInfo
): Promise<YjsSession> {
  const doc = new Y.Doc();
  const blocks = doc.getArray<Y.Map<unknown>>('blocks');

  // Offline queue — buffers updates while disconnected.
  const queue = new OfflineQueue(docId);
  await queue.init();

  // WebSocket provider (y-websocket).
  const provider = new WebsocketProvider(`${wsUrl}/ws/sync`, docId, doc, {
    connect: true,
  });

  const awareness = new AwarenessManager(doc, user);

  // When we reconnect, replay any queued updates.
  provider.on('status', async (event: { status: string }) => {
    if (event.status === 'connected') {
      await queue.replay((update) => {
        // Re-apply locally (already in the doc) and send to server.
        provider.ws?.send(update);
      });
    }
  });

  // While offline, enqueue outgoing updates.
  doc.on('update', (update: Uint8Array, origin: unknown) => {
    // Only queue updates that originated locally (not from the provider itself).
    if (origin !== provider && provider.wsconnected === false) {
      queue.enqueue(update);
    }
  });

  function destroy(): void {
    awareness.destroy();
    provider.disconnect();
    doc.destroy();
  }

  return { doc, provider, awareness, blocks, destroy };
}

export { OfflineQueue } from './offline';
export { AwarenessManager } from './awareness';
export type { YjsSession, UserInfo };

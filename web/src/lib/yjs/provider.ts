/**
 * WebSocket provider wrapper around y-websocket.
 */

import { WebsocketProvider } from 'y-websocket';
import type { Doc } from 'yjs';

export interface ProviderOptions {
  /** WebSocket server URL, e.g. "ws://localhost:3001/ws/sync" */
  serverUrl: string;
  /** The document/room name to sync. */
  roomName: string;
  /** The Yjs Doc instance to sync. */
  doc: Doc;
  /** Connect automatically on creation (default true). */
  autoConnect?: boolean;
}

export class YjsProvider {
  private ws: WebsocketProvider;

  constructor(options: ProviderOptions) {
    this.ws = new WebsocketProvider(
      options.serverUrl,
      options.roomName,
      options.doc,
      { connect: options.autoConnect ?? true },
    );
  }

  /** Whether the WebSocket is currently connected. */
  get connected(): boolean {
    return this.ws.wsconnected;
  }

  /** Manually connect. */
  connect(): void {
    this.ws.connect();
  }

  /** Manually disconnect. */
  disconnect(): void {
    this.ws.disconnect();
  }

  /** Destroy the provider and clean up resources. */
  destroy(): void {
    this.ws.destroy();
  }

  /** Access the underlying y-websocket provider if needed. */
  get raw(): WebsocketProvider {
    return this.ws;
  }
}

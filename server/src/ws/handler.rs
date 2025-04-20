//! WebSocket upgrade handler for real-time document synchronization.
//!
//! Clients connect to `/ws/sync/{doc_id}` and exchange yrs sync protocol
//! messages.  On connect the current document state is streamed as a
//! SyncStep1/SyncStep2 handshake; subsequent binary frames are CRDT updates
//! forwarded to every other client in the same room.
//!
//! Awareness frames (byte 0 == 0x02) are decoded, stored in the room's
//! AwarenessStore, and re-broadcast to all other clients.

use axum::{
    extract::{Path, State, WebSocketUpgrade},
    response::Response,
};
use axum::extract::ws::{Message, WebSocket};
use futures_util::{SinkExt, StreamExt};
use std::sync::Arc;
use tokio::sync::broadcast;
use tracing::{debug, error, info, warn};

use crate::ws::presence::{
    decode_awareness_frame, encode_awareness_frame, encode_leave_frame, AwarenessStore, MSG_AWARENESS,
};
use crate::ws::room::RoomManager;

/// Shared application state required by the WebSocket handler.
pub struct WsState {
    pub room_manager: Arc<RoomManager>,
}

/// Axum handler — upgrades the HTTP connection to a WebSocket connection.
pub async fn ws_handler(
    ws: WebSocketUpgrade,
    Path(doc_id): Path<String>,
    State(state): State<Arc<WsState>>,
) -> Response {
    let room_manager = Arc::clone(&state.room_manager);
    ws.on_upgrade(move |socket| handle_socket(socket, doc_id, room_manager))
}

/// Drive a single WebSocket connection for `doc_id`.
async fn handle_socket(socket: WebSocket, doc_id: String, room_manager: Arc<RoomManager>) {
    info!("WS client connected for doc {}", doc_id);

    let (mut sender, mut receiver) = socket.split();

    // Join (or create) the room for this document.
    let (mut broadcast_rx, client_id) = room_manager.join(&doc_id).await;

    // Per-room awareness store (shared via RoomManager).
    let awareness = Arc::new(AwarenessStore::new());
    let awareness_broadcast = Arc::clone(&awareness);

    // --- Initial state sync (SyncStep1 → server SyncStep2) ---
    {
        let rooms = room_manager.rooms.read().await;
        if let Some(room) = rooms.get(&doc_id) {
            let room = room.read().await;

            let sv_bytes = room.doc_sync.state_vector_bytes();
            let mut msg = vec![0u8, 1u8]; // sync type, step 1
            msg.extend_from_slice(&sv_bytes);
            if sender.send(Message::Binary(msg.into())).await.is_err() {
                warn!("Failed to send SyncStep1 to client {}", client_id);
                return;
            }

            let state_bytes = room.doc_sync.encode_state_as_update();
            let mut msg2 = vec![0u8, 2u8]; // sync type, step 2
            msg2.extend_from_slice(&state_bytes);
            if sender.send(Message::Binary(msg2.into())).await.is_err() {
                warn!("Failed to send SyncStep2 to client {}", client_id);
                return;
            }
        }
    }

    // Spawn a task to forward broadcast messages to this client.
    let mut send_task = tokio::spawn(async move {
        loop {
            match broadcast_rx.recv().await {
                Ok(data) => {
                    if sender.send(Message::Binary(data.into())).await.is_err() {
                        break;
                    }
                }
                Err(broadcast::error::RecvError::Lagged(n)) => {
                    warn!("WS send task lagged by {} messages", n);
                }
                Err(broadcast::error::RecvError::Closed) => break,
            }
        }
    });

    // Receive loop — handle sync updates and awareness frames.
    let room_manager2 = Arc::clone(&room_manager);
    let doc_id2 = doc_id.clone();
    let mut recv_task = tokio::spawn(async move {
        while let Some(Ok(msg)) = receiver.next().await {
            match msg {
                Message::Binary(data) => {
                    if data.is_empty() {
                        continue;
                    }
                    if data[0] == MSG_AWARENESS {
                        // Awareness / presence frame.
                        if let Some((cid, state)) = decode_awareness_frame(&data) {
                            awareness_broadcast.upsert(cid, state.clone()).await;
                            let frame = encode_awareness_frame(cid, &state);
                            room_manager2.broadcast(&doc_id2, frame).await;
                        }
                    } else {
                        // CRDT sync frame — apply + broadcast.
                        {
                            let rooms = room_manager2.rooms.read().await;
                            if let Some(room) = rooms.get(&doc_id2) {
                                let mut room = room.write().await;
                                if let Err(e) = room.doc_sync.apply_update(&data) {
                                    error!("Failed to apply update: {:?}", e);
                                }
                            }
                        }
                        room_manager2.broadcast(&doc_id2, data.to_vec()).await;
                    }
                }
                Message::Text(_) => {}
                Message::Close(_) => {
                    debug!("Client {} closing", client_id);
                    break;
                }
                _ => {}
            }
        }
    });

    tokio::select! {
        _ = &mut send_task => recv_task.abort(),
        _ = &mut recv_task => send_task.abort(),
    }

    // Broadcast awareness leave and clean up.
    let leave_frame = encode_leave_frame(client_id);
    room_manager.broadcast(&doc_id, leave_frame).await;
    awareness.remove(client_id).await;
    room_manager.leave(&doc_id, client_id).await;
    info!("WS client {} disconnected from doc {}", client_id, doc_id);
}

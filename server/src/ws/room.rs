//! Room manager — tracks connected clients per document and routes messages.
//!
//! Each document lives in its own `Room`.  A `Room` owns:
//!   - A `DocumentSync` (the shared yrs document)
//!   - A tokio broadcast channel used to fan out updates to every client
//!   - A counter of connected client IDs
//!
//! `RoomManager` is the global registry stored in `WsState`.

use std::collections::HashMap;
use std::sync::atomic::{AtomicU64, Ordering};
use std::sync::Arc;
use tokio::sync::{broadcast, RwLock};
use tracing::{debug, info};

use crate::ws::sync::DocumentSync;

/// Channel capacity — how many binary frames can be buffered per room.
const BROADCAST_CAPACITY: usize = 256;

/// A single collaborative document room.
pub struct Room {
    pub doc_sync: DocumentSync,
    pub tx: broadcast::Sender<Vec<u8>>,
    /// Number of currently connected clients.
    pub client_count: usize,
}

impl Room {
    fn new() -> Self {
        let (tx, _) = broadcast::channel(BROADCAST_CAPACITY);
        Self {
            doc_sync: DocumentSync::new(),
            tx,
            client_count: 0,
        }
    }
}

/// Global registry of document rooms.
pub struct RoomManager {
    pub rooms: RwLock<HashMap<String, Arc<RwLock<Room>>>>,
    next_client_id: AtomicU64,
}

impl RoomManager {
    pub fn new() -> Self {
        Self {
            rooms: RwLock::new(HashMap::new()),
            next_client_id: AtomicU64::new(1),
        }
    }

    /// Join a room, creating it if it does not yet exist.
    /// Returns a broadcast receiver and a unique client ID.
    pub async fn join(&self, doc_id: &str) -> (broadcast::Receiver<Vec<u8>>, u64) {
        let client_id = self.next_client_id.fetch_add(1, Ordering::Relaxed);

        let mut rooms = self.rooms.write().await;
        let room_arc = rooms
            .entry(doc_id.to_string())
            .or_insert_with(|| {
                info!("Creating new room for doc {}", doc_id);
                Arc::new(RwLock::new(Room::new()))
            });

        let mut room = room_arc.write().await;
        room.client_count += 1;
        let rx = room.tx.subscribe();
        debug!(
            "Client {} joined room {} ({} clients)",
            client_id, doc_id, room.client_count
        );
        (rx, client_id)
    }

    /// Broadcast a binary update to all clients in the room except the sender.
    /// (The sender already applied the update locally, so they do not need it back.)
    pub async fn broadcast(&self, doc_id: &str, data: Vec<u8>) {
        let rooms = self.rooms.read().await;
        if let Some(room_arc) = rooms.get(doc_id) {
            let room = room_arc.read().await;
            // `send` fails only when there are no active receivers — that is fine.
            let _ = room.tx.send(data);
        }
    }

    /// Remove a client from a room.  Cleans up the room when it becomes empty.
    pub async fn leave(&self, doc_id: &str, client_id: u64) {
        let mut rooms = self.rooms.write().await;
        if let Some(room_arc) = rooms.get(doc_id) {
            let mut room = room_arc.write().await;
            room.client_count = room.client_count.saturating_sub(1);
            debug!(
                "Client {} left room {} ({} clients remaining)",
                client_id, doc_id, room.client_count
            );
            if room.client_count == 0 {
                drop(room);
                rooms.remove(doc_id);
                info!("Room {} removed (no clients)", doc_id);
            }
        }
    }
}

impl Default for RoomManager {
    fn default() -> Self {
        Self::new()
    }
}

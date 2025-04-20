//! Presence / awareness protocol for collaborative editing.
//!
//! Awareness state is kept separately from the CRDT document.  Each client
//! broadcasts its cursor position, selection, and display name.  The server
//! relays these messages to everyone else in the room without persisting them.
//!
//! Message wire format (binary):
//!   byte 0   : message type  0x02 = awareness update
//!   bytes 1-8: client_id (u64 big-endian)
//!   remaining: JSON-encoded `AwarenessState`

use serde::{Deserialize, Serialize};
use std::collections::HashMap;
use std::sync::Arc;
use tokio::sync::RwLock;
use tracing::debug;

/// Colour assigned to each client for cursor rendering.
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct CursorColor {
    pub light: String,
    pub dark: String,
}

/// Cursor position within the Yjs document.
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct CursorPosition {
    /// Index of the block the cursor is in.
    pub block_index: u32,
    /// Offset within that block's text content.
    pub offset: u32,
}

/// Selection range (anchor + head positions).
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SelectionRange {
    pub anchor: CursorPosition,
    pub head: CursorPosition,
}

/// Full awareness state for one connected client.
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct AwarenessState {
    pub client_id: u64,
    pub user_id: String,
    pub name: String,
    pub color: CursorColor,
    pub cursor: Option<CursorPosition>,
    pub selection: Option<SelectionRange>,
}

/// Awareness message types.
pub const MSG_AWARENESS: u8 = 0x02;

/// Decode a raw awareness update frame.
/// Returns (client_id, awareness_state) or None if the frame is malformed.
pub fn decode_awareness_frame(data: &[u8]) -> Option<(u64, AwarenessState)> {
    if data.len() < 9 || data[0] != MSG_AWARENESS {
        return None;
    }
    let client_id = u64::from_be_bytes(data[1..9].try_into().ok()?);
    let state: AwarenessState = serde_json::from_slice(&data[9..]).ok()?;
    Some((client_id, state))
}

/// Encode an awareness update frame to send to peers.
pub fn encode_awareness_frame(client_id: u64, state: &AwarenessState) -> Vec<u8> {
    let mut buf = Vec::with_capacity(64);
    buf.push(MSG_AWARENESS);
    buf.extend_from_slice(&client_id.to_be_bytes());
    let json = serde_json::to_vec(state).unwrap_or_default();
    buf.extend_from_slice(&json);
    buf
}

/// Encodes a "client left" tombstone so peers can remove the cursor.
pub fn encode_leave_frame(client_id: u64) -> Vec<u8> {
    let tombstone = AwarenessState {
        client_id,
        user_id: String::new(),
        name: String::new(),
        color: CursorColor {
            light: String::new(),
            dark: String::new(),
        },
        cursor: None,
        selection: None,
    };
    encode_awareness_frame(client_id, &tombstone)
}

/// Per-room awareness registry.  Stores the latest state for every client.
pub struct AwarenessStore {
    inner: RwLock<HashMap<u64, AwarenessState>>,
}

impl AwarenessStore {
    pub fn new() -> Self {
        Self {
            inner: RwLock::new(HashMap::new()),
        }
    }

    /// Insert or update the awareness state for a client.
    pub async fn upsert(&self, client_id: u64, state: AwarenessState) {
        let mut map = self.inner.write().await;
        debug!("Awareness upsert for client {}", client_id);
        map.insert(client_id, state);
    }

    /// Remove a client's awareness (on disconnect).
    pub async fn remove(&self, client_id: u64) {
        let mut map = self.inner.write().await;
        map.remove(&client_id);
        debug!("Awareness removed for client {}", client_id);
    }

    /// Return the full awareness snapshot for all clients.
    pub async fn snapshot(&self) -> Vec<AwarenessState> {
        let map = self.inner.read().await;
        map.values().cloned().collect()
    }
}

impl Default for AwarenessStore {
    fn default() -> Self {
        Self::new()
    }
}

//! CRDT synchronization layer wrapping the yrs (Yjs Rust port) document.
//!
//! `DocumentSync` owns a yrs `Doc` and exposes the three operations needed
//! for the Yjs sync protocol:
//!   1. `state_vector_bytes`   — our current knowledge (SyncStep1 payload)
//!   2. `encode_state_as_update` — full document update (SyncStep2 payload)
//!   3. `apply_update`          — merge a remote binary update into the doc

use yrs::{updates::decoder::Decode, Doc, ReadTxn, StateVector, Transact, Update};
use yrs::updates::encoder::Encode;

/// Wraps a yrs `Doc` and provides the binary sync protocol helpers.
pub struct DocumentSync {
    doc: Doc,
}

impl DocumentSync {
    /// Create a new, empty document.
    pub fn new() -> Self {
        Self { doc: Doc::new() }
    }

    /// Create a document pre-loaded from a persisted binary update blob.
    pub fn from_update(data: &[u8]) -> Result<Self, yrs::error::UpdateError> {
        let ds = Self::new();
        ds.apply_update(data)?;
        Ok(ds)
    }

    /// Encode the current state vector (used in SyncStep1).
    pub fn state_vector_bytes(&self) -> Vec<u8> {
        let txn = self.doc.transact();
        txn.state_vector().encode_v1()
    }

    /// Encode the entire document state as a single update binary.
    /// This is sent as SyncStep2 to bring a new client up-to-date.
    pub fn encode_state_as_update(&self) -> Vec<u8> {
        let txn = self.doc.transact();
        txn.encode_state_as_update_v1(&StateVector::default())
    }

    /// Encode updates that the remote is missing, given their state vector.
    pub fn encode_diff(&self, remote_sv_bytes: &[u8]) -> Result<Vec<u8>, yrs::error::UpdateError> {
        let sv = StateVector::decode_v1(remote_sv_bytes)
            .map_err(|_| yrs::error::UpdateError::UnexpectedEOF)?;
        let txn = self.doc.transact();
        Ok(txn.encode_state_as_update_v1(&sv))
    }

    /// Apply a binary update (v1 encoding) to the document.
    pub fn apply_update(&self, data: &[u8]) -> Result<(), yrs::error::UpdateError> {
        let update = Update::decode_v1(data)?;
        let mut txn = self.doc.transact_mut();
        txn.apply_update(update)?;
        Ok(())
    }
}

impl Default for DocumentSync {
    fn default() -> Self {
        Self::new()
    }
}

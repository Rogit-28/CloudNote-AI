//! Yjs document persistence — load, save, and compact CRDT state using yrs.

use sqlx::PgPool;
use uuid::Uuid;
use yrs::{Doc, ReadTxn, Transact, Update};

use crate::db::yjs as yjs_db;

/// High-level persistence operations for Yjs documents backed by PostgreSQL.
#[derive(Clone)]
pub struct YjsPersistence {
    pool: PgPool,
}

impl YjsPersistence {
    pub fn new(pool: PgPool) -> Self {
        Self { pool }
    }

    /// Load the full document state by applying the snapshot and any subsequent
    /// incremental updates.  Returns a `yrs::Doc` ready for use.
    pub async fn load_document(&self, doc_id: Uuid) -> Result<Doc, crate::error::AppError> {
        let record = yjs_db::find_document(&self.pool, doc_id)
            .await?
            .ok_or_else(|| crate::error::AppError::NotFound(format!("yjs document {doc_id} not found")))?;

        let doc = Doc::new();

        // Apply the stored snapshot first.
        if let Some(snapshot) = &record.snapshot {
            let update = Update::decode_v1(snapshot)
                .map_err(|e| crate::error::AppError::Internal(format!("snapshot decode: {e}")))?;
            let mut txn = doc.transact_mut();
            txn.apply_update(update)
                .map_err(|e| crate::error::AppError::Internal(format!("snapshot apply: {e}")))?;
        }

        // Apply incremental updates.
        let updates = yjs_db::get_all_updates(&self.pool, doc_id).await?;
        for upd in &updates {
            let update = Update::decode_v1(&upd.update_data)
                .map_err(|e| crate::error::AppError::Internal(format!("update decode: {e}")))?;
            let mut txn = doc.transact_mut();
            txn.apply_update(update)
                .map_err(|e| crate::error::AppError::Internal(format!("update apply: {e}")))?;
        }

        Ok(doc)
    }

    /// Save an incremental update for a document.
    pub async fn save_update(
        &self,
        doc_id: Uuid,
        update: &[u8],
    ) -> Result<(), crate::error::AppError> {
        yjs_db::append_update(&self.pool, doc_id, update).await?;
        Ok(())
    }

    /// Compact all incremental updates into a single snapshot, then remove the
    /// compacted updates from the log.
    pub async fn compact(&self, doc_id: Uuid) -> Result<(), crate::error::AppError> {
        let doc = self.load_document(doc_id).await?;
        let txn = doc.transact();
        let state_vector = txn.state_vector().encode_v1();
        let snapshot = txn.encode_state_as_update_v1(&yrs::StateVector::default());

        yjs_db::save_snapshot(&self.pool, doc_id, &state_vector, &snapshot).await?;

        // Delete all updates (they are now included in the snapshot).
        let updates = yjs_db::get_all_updates(&self.pool, doc_id).await?;
        if let Some(last) = updates.last() {
            yjs_db::delete_updates_before(&self.pool, doc_id, last.id).await?;
        }
        Ok(())
    }
}

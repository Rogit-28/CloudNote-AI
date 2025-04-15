//! Yjs document data-access layer.

use sqlx::PgPool;
use uuid::Uuid;

use super::models::{YjsDocument, YjsUpdate};

/// Find a Yjs document by its primary key.
pub async fn find_document(pool: &PgPool, id: Uuid) -> Result<Option<YjsDocument>, sqlx::Error> {
    sqlx::query_as::<_, YjsDocument>("SELECT * FROM yjs_documents WHERE id = $1")
        .bind(id)
        .fetch_optional(pool)
        .await
}

/// Create a new Yjs document for a workspace.
pub async fn create_document(pool: &PgPool, workspace_id: Uuid) -> Result<YjsDocument, sqlx::Error> {
    sqlx::query_as::<_, YjsDocument>(
        "INSERT INTO yjs_documents (workspace_id) VALUES ($1) RETURNING *",
    )
    .bind(workspace_id)
    .fetch_one(pool)
    .await
}

/// Save a full document snapshot (state vector + encoded state).
pub async fn save_snapshot(
    pool: &PgPool,
    id: Uuid,
    state_vector: &[u8],
    snapshot: &[u8],
) -> Result<YjsDocument, sqlx::Error> {
    sqlx::query_as::<_, YjsDocument>(
        r#"UPDATE yjs_documents
           SET state_vector    = $2,
               snapshot        = $3,
               snapshot_version = snapshot_version + 1,
               updated_at      = NOW()
           WHERE id = $1
           RETURNING *"#,
    )
    .bind(id)
    .bind(state_vector)
    .bind(snapshot)
    .fetch_one(pool)
    .await
}

/// Append an incremental update to the log.
pub async fn append_update(
    pool: &PgPool,
    document_id: Uuid,
    update_data: &[u8],
) -> Result<YjsUpdate, sqlx::Error> {
    sqlx::query_as::<_, YjsUpdate>(
        "INSERT INTO yjs_updates (document_id, update_data) VALUES ($1, $2) RETURNING *",
    )
    .bind(document_id)
    .bind(update_data)
    .fetch_one(pool)
    .await
}

/// Get all updates since the given update ID (exclusive).
pub async fn get_updates_since(
    pool: &PgPool,
    document_id: Uuid,
    since_id: i64,
) -> Result<Vec<YjsUpdate>, sqlx::Error> {
    sqlx::query_as::<_, YjsUpdate>(
        r#"SELECT * FROM yjs_updates
           WHERE document_id = $1 AND id > $2
           ORDER BY id ASC"#,
    )
    .bind(document_id)
    .bind(since_id)
    .fetch_all(pool)
    .await
}

/// Get all updates for a document (for compaction).
pub async fn get_all_updates(
    pool: &PgPool,
    document_id: Uuid,
) -> Result<Vec<YjsUpdate>, sqlx::Error> {
    sqlx::query_as::<_, YjsUpdate>(
        "SELECT * FROM yjs_updates WHERE document_id = $1 ORDER BY id ASC",
    )
    .bind(document_id)
    .fetch_all(pool)
    .await
}

/// Delete updates up to (inclusive) the given update ID after compaction.
pub async fn delete_updates_before(
    pool: &PgPool,
    document_id: Uuid,
    up_to_id: i64,
) -> Result<u64, sqlx::Error> {
    let result = sqlx::query(
        "DELETE FROM yjs_updates WHERE document_id = $1 AND id <= $2",
    )
    .bind(document_id)
    .bind(up_to_id)
    .execute(pool)
    .await?;
    Ok(result.rows_affected())
}

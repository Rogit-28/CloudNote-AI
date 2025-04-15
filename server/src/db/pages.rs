//! Page data-access layer.

use sqlx::PgPool;
use uuid::Uuid;

use super::models::Page;

/// Find a page by primary key (excludes soft-deleted).
pub async fn find_by_id(pool: &PgPool, id: Uuid) -> Result<Option<Page>, sqlx::Error> {
    sqlx::query_as::<_, Page>("SELECT * FROM pages WHERE id = $1 AND deleted_at IS NULL")
        .bind(id)
        .fetch_optional(pool)
        .await
}

/// List all pages in a workspace (top-level only when parent_id IS NULL).
pub async fn list_by_workspace(
    pool: &PgPool,
    workspace_id: Uuid,
    parent_id: Option<Uuid>,
) -> Result<Vec<Page>, sqlx::Error> {
    match parent_id {
        Some(pid) => {
            sqlx::query_as::<_, Page>(
                r#"SELECT * FROM pages
                   WHERE workspace_id = $1 AND parent_id = $2 AND deleted_at IS NULL
                   ORDER BY created_at ASC"#,
            )
            .bind(workspace_id)
            .bind(pid)
            .fetch_all(pool)
            .await
        }
        None => {
            sqlx::query_as::<_, Page>(
                r#"SELECT * FROM pages
                   WHERE workspace_id = $1 AND parent_id IS NULL AND deleted_at IS NULL
                   ORDER BY created_at ASC"#,
            )
            .bind(workspace_id)
            .fetch_all(pool)
            .await
        }
    }
}

/// Create a new page with an optional Yjs document.
pub async fn create_page(
    pool: &PgPool,
    workspace_id: Uuid,
    title: Option<&str>,
    parent_id: Option<Uuid>,
    is_canvas: bool,
    created_by: Option<Uuid>,
) -> Result<Page, sqlx::Error> {
    // Create a Yjs document for the page.
    let yjs_doc_id: Uuid = sqlx::query_scalar(
        "INSERT INTO yjs_documents (workspace_id) VALUES ($1) RETURNING id",
    )
    .bind(workspace_id)
    .fetch_one(pool)
    .await?;

    sqlx::query_as::<_, Page>(
        r#"INSERT INTO pages (workspace_id, title, parent_id, is_canvas, yjs_document_id, created_by)
           VALUES ($1, $2, $3, $4, $5, $6)
           RETURNING *"#,
    )
    .bind(workspace_id)
    .bind(title)
    .bind(parent_id)
    .bind(is_canvas)
    .bind(yjs_doc_id)
    .bind(created_by)
    .fetch_one(pool)
    .await
}

/// Update mutable fields on a page.
pub async fn update_page(
    pool: &PgPool,
    id: Uuid,
    title: Option<&str>,
    icon: Option<&str>,
    cover_url: Option<&str>,
) -> Result<Page, sqlx::Error> {
    sqlx::query_as::<_, Page>(
        r#"UPDATE pages
           SET title     = COALESCE($2, title),
               icon      = COALESCE($3, icon),
               cover_url = COALESCE($4, cover_url),
               updated_at = NOW()
           WHERE id = $1 AND deleted_at IS NULL
           RETURNING *"#,
    )
    .bind(id)
    .bind(title)
    .bind(icon)
    .bind(cover_url)
    .fetch_one(pool)
    .await
}

/// Soft-delete a page.
pub async fn delete_page(pool: &PgPool, id: Uuid) -> Result<(), sqlx::Error> {
    sqlx::query("UPDATE pages SET deleted_at = NOW() WHERE id = $1")
        .bind(id)
        .execute(pool)
        .await?;
    Ok(())
}

/// Move a page to a new parent.
pub async fn move_page(
    pool: &PgPool,
    id: Uuid,
    new_parent_id: Option<Uuid>,
) -> Result<Page, sqlx::Error> {
    sqlx::query_as::<_, Page>(
        r#"UPDATE pages
           SET parent_id = $2, updated_at = NOW()
           WHERE id = $1 AND deleted_at IS NULL
           RETURNING *"#,
    )
    .bind(id)
    .bind(new_parent_id)
    .fetch_one(pool)
    .await
}

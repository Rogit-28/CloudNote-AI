//! Workspace data-access layer.

use sqlx::PgPool;
use uuid::Uuid;

use super::models::{Workspace, WorkspaceMember};

/// Find a workspace by primary key.
pub async fn find_by_id(pool: &PgPool, id: Uuid) -> Result<Option<Workspace>, sqlx::Error> {
    sqlx::query_as::<_, Workspace>("SELECT * FROM workspaces WHERE id = $1")
        .bind(id)
        .fetch_optional(pool)
        .await
}

/// List workspaces the given user belongs to.
pub async fn list_for_user(pool: &PgPool, user_id: Uuid) -> Result<Vec<Workspace>, sqlx::Error> {
    sqlx::query_as::<_, Workspace>(
        r#"SELECT w.* FROM workspaces w
           INNER JOIN workspace_members wm ON wm.workspace_id = w.id
           WHERE wm.user_id = $1
           ORDER BY w.updated_at DESC"#,
    )
    .bind(user_id)
    .fetch_all(pool)
    .await
}

/// Create a workspace and add the owner as an admin member.
pub async fn create_workspace(
    pool: &PgPool,
    name: &str,
    icon: Option<&str>,
    owner_id: Uuid,
) -> Result<Workspace, sqlx::Error> {
    let workspace = sqlx::query_as::<_, Workspace>(
        r#"INSERT INTO workspaces (name, icon, owner_id)
           VALUES ($1, $2, $3)
           RETURNING *"#,
    )
    .bind(name)
    .bind(icon)
    .bind(owner_id)
    .fetch_one(pool)
    .await?;

    // Add owner as admin member automatically.
    sqlx::query(
        "INSERT INTO workspace_members (workspace_id, user_id, role) VALUES ($1, $2, 'admin')",
    )
    .bind(workspace.id)
    .bind(owner_id)
    .execute(pool)
    .await?;

    Ok(workspace)
}

/// Update a workspace's name, icon, or settings.
pub async fn update_workspace(
    pool: &PgPool,
    id: Uuid,
    name: Option<&str>,
    icon: Option<&str>,
    settings: Option<&serde_json::Value>,
) -> Result<Workspace, sqlx::Error> {
    sqlx::query_as::<_, Workspace>(
        r#"UPDATE workspaces
           SET name     = COALESCE($2, name),
               icon     = COALESCE($3, icon),
               settings = COALESCE($4, settings),
               updated_at = NOW()
           WHERE id = $1
           RETURNING *"#,
    )
    .bind(id)
    .bind(name)
    .bind(icon)
    .bind(settings)
    .fetch_one(pool)
    .await
}

/// Permanently delete a workspace.
pub async fn delete_workspace(pool: &PgPool, id: Uuid) -> Result<(), sqlx::Error> {
    sqlx::query("DELETE FROM workspaces WHERE id = $1")
        .bind(id)
        .execute(pool)
        .await?;
    Ok(())
}

/// Add a member to a workspace.
pub async fn add_member(
    pool: &PgPool,
    workspace_id: Uuid,
    user_id: Uuid,
    role: &str,
) -> Result<WorkspaceMember, sqlx::Error> {
    sqlx::query_as::<_, WorkspaceMember>(
        r#"INSERT INTO workspace_members (workspace_id, user_id, role)
           VALUES ($1, $2, $3)
           ON CONFLICT (workspace_id, user_id) DO UPDATE SET role = EXCLUDED.role
           RETURNING *"#,
    )
    .bind(workspace_id)
    .bind(user_id)
    .bind(role)
    .fetch_one(pool)
    .await
}

/// Remove a member from a workspace.
pub async fn remove_member(
    pool: &PgPool,
    workspace_id: Uuid,
    user_id: Uuid,
) -> Result<(), sqlx::Error> {
    sqlx::query("DELETE FROM workspace_members WHERE workspace_id = $1 AND user_id = $2")
        .bind(workspace_id)
        .bind(user_id)
        .execute(pool)
        .await?;
    Ok(())
}

/// Check whether a user is a member of a workspace, returning the role if so.
pub async fn get_member_role(
    pool: &PgPool,
    workspace_id: Uuid,
    user_id: Uuid,
) -> Result<Option<String>, sqlx::Error> {
    let row: Option<WorkspaceMember> = sqlx::query_as::<_, WorkspaceMember>(
        "SELECT * FROM workspace_members WHERE workspace_id = $1 AND user_id = $2",
    )
    .bind(workspace_id)
    .bind(user_id)
    .fetch_optional(pool)
    .await?;
    Ok(row.map(|m| m.role))
}

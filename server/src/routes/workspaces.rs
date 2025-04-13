//! Workspace routes — full CRUD backed by the database layer.

use axum::{
    extract::{Path, State},
    routing::{delete, get, post, put},
    Json, Router,
};
use serde::Deserialize;
use std::sync::Arc;
use uuid::Uuid;

use crate::auth::middleware::{AuthUser, OptionalAuth};
use crate::db::{models::Workspace, workspaces as ws_db};
use crate::error::{AppError, Result};
use crate::AppState;

#[derive(Debug, Deserialize)]
pub struct CreateWorkspaceRequest {
    pub name: String,
    pub icon: Option<String>,
}

#[derive(Debug, Deserialize)]
pub struct UpdateWorkspaceRequest {
    pub name: Option<String>,
    pub icon: Option<String>,
    pub settings: Option<serde_json::Value>,
}

/// GET /workspaces — list workspaces for the authenticated user.
async fn list_workspaces(
    auth: AuthUser,
    State(state): State<Arc<AppState>>,
) -> Result<Json<Vec<Workspace>>> {
    let pool = state
        .db
        .as_ref()
        .ok_or_else(|| AppError::Internal("database not available".into()))?
        .pool();

    let workspaces = ws_db::list_for_user(pool, auth.id).await?;
    Ok(Json(workspaces))
}

/// GET /workspaces/{id}
async fn get_workspace(
    auth: AuthUser,
    State(state): State<Arc<AppState>>,
    Path(id): Path<Uuid>,
) -> Result<Json<Workspace>> {
    let pool = state
        .db
        .as_ref()
        .ok_or_else(|| AppError::Internal("database not available".into()))?
        .pool();

    // Verify membership.
    ws_db::get_member_role(pool, id, auth.id)
        .await?
        .ok_or_else(|| AppError::Forbidden("not a workspace member".into()))?;

    let workspace = ws_db::find_by_id(pool, id)
        .await?
        .ok_or_else(|| AppError::NotFound(format!("workspace {id} not found")))?;

    Ok(Json(workspace))
}

/// POST /workspaces
async fn create_workspace(
    auth: AuthUser,
    State(state): State<Arc<AppState>>,
    Json(req): Json<CreateWorkspaceRequest>,
) -> Result<Json<Workspace>> {
    let pool = state
        .db
        .as_ref()
        .ok_or_else(|| AppError::Internal("database not available".into()))?
        .pool();

    let workspace = ws_db::create_workspace(pool, &req.name, req.icon.as_deref(), auth.id).await?;
    Ok(Json(workspace))
}

/// PUT /workspaces/{id}
async fn update_workspace(
    auth: AuthUser,
    State(state): State<Arc<AppState>>,
    Path(id): Path<Uuid>,
    Json(req): Json<UpdateWorkspaceRequest>,
) -> Result<Json<Workspace>> {
    let pool = state
        .db
        .as_ref()
        .ok_or_else(|| AppError::Internal("database not available".into()))?
        .pool();

    // Only admins/owners can update.
    let role = ws_db::get_member_role(pool, id, auth.id)
        .await?
        .ok_or_else(|| AppError::Forbidden("not a workspace member".into()))?;

    if role != "admin" && role != "owner" {
        return Err(AppError::Forbidden("insufficient permissions".into()));
    }

    let workspace = ws_db::update_workspace(
        pool,
        id,
        req.name.as_deref(),
        req.icon.as_deref(),
        req.settings.as_ref(),
    )
    .await?;

    Ok(Json(workspace))
}

/// DELETE /workspaces/{id}
async fn delete_workspace_handler(
    auth: AuthUser,
    State(state): State<Arc<AppState>>,
    Path(id): Path<Uuid>,
) -> Result<Json<serde_json::Value>> {
    let pool = state
        .db
        .as_ref()
        .ok_or_else(|| AppError::Internal("database not available".into()))?
        .pool();

    let ws = ws_db::find_by_id(pool, id)
        .await?
        .ok_or_else(|| AppError::NotFound(format!("workspace {id} not found")))?;

    if ws.owner_id != auth.id {
        return Err(AppError::Forbidden("only the owner can delete a workspace".into()));
    }

    ws_db::delete_workspace(pool, id).await?;
    Ok(Json(serde_json::json!({ "deleted": true })))
}

pub fn routes() -> Router<Arc<AppState>> {
    Router::new()
        .route("/", get(list_workspaces).post(create_workspace))
        .route(
            "/{id}",
            get(get_workspace)
                .put(update_workspace)
                .delete(delete_workspace_handler),
        )
}

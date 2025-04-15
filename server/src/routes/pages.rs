//! Page routes — CRUD scoped to a workspace.

use axum::{
    extract::{Path, Query, State},
    routing::{delete, get, post, put},
    Json, Router,
};
use serde::Deserialize;
use std::sync::Arc;
use uuid::Uuid;

use crate::auth::middleware::AuthUser;
use crate::db::{models::Page, pages as pages_db, workspaces as ws_db};
use crate::error::{AppError, Result};
use crate::AppState;

#[derive(Debug, Deserialize)]
pub struct CreatePageRequest {
    pub title: Option<String>,
    pub parent_id: Option<Uuid>,
    #[serde(default)]
    pub is_canvas: bool,
}

#[derive(Debug, Deserialize)]
pub struct UpdatePageRequest {
    pub title: Option<String>,
    pub icon: Option<String>,
    pub cover_url: Option<String>,
}

#[derive(Debug, Deserialize)]
pub struct MovePageRequest {
    pub parent_id: Option<Uuid>,
}

#[derive(Debug, Deserialize)]
pub struct ListPagesQuery {
    pub parent_id: Option<Uuid>,
}

/// Helper — get pool or fail.
fn require_db(state: &AppState) -> Result<&sqlx::PgPool> {
    state
        .db
        .as_ref()
        .map(|d| d.pool())
        .ok_or_else(|| AppError::Internal("database not available".into()))
}

/// GET /workspaces/{workspace_id}/pages
async fn list_pages(
    auth: AuthUser,
    State(state): State<Arc<AppState>>,
    Path(workspace_id): Path<Uuid>,
    Query(query): Query<ListPagesQuery>,
) -> Result<Json<Vec<Page>>> {
    let pool = require_db(&state)?;
    ws_db::get_member_role(pool, workspace_id, auth.id)
        .await?
        .ok_or_else(|| AppError::Forbidden("not a workspace member".into()))?;

    let pages = pages_db::list_by_workspace(pool, workspace_id, query.parent_id).await?;
    Ok(Json(pages))
}

/// POST /workspaces/{workspace_id}/pages
async fn create_page(
    auth: AuthUser,
    State(state): State<Arc<AppState>>,
    Path(workspace_id): Path<Uuid>,
    Json(req): Json<CreatePageRequest>,
) -> Result<Json<Page>> {
    let pool = require_db(&state)?;
    ws_db::get_member_role(pool, workspace_id, auth.id)
        .await?
        .ok_or_else(|| AppError::Forbidden("not a workspace member".into()))?;

    let page = pages_db::create_page(
        pool,
        workspace_id,
        req.title.as_deref(),
        req.parent_id,
        req.is_canvas,
        Some(auth.id),
    )
    .await?;

    Ok(Json(page))
}

/// GET /workspaces/{workspace_id}/pages/{page_id}
async fn get_page(
    auth: AuthUser,
    State(state): State<Arc<AppState>>,
    Path((workspace_id, page_id)): Path<(Uuid, Uuid)>,
) -> Result<Json<Page>> {
    let pool = require_db(&state)?;
    ws_db::get_member_role(pool, workspace_id, auth.id)
        .await?
        .ok_or_else(|| AppError::Forbidden("not a workspace member".into()))?;

    let page = pages_db::find_by_id(pool, page_id)
        .await?
        .ok_or_else(|| AppError::NotFound(format!("page {page_id} not found")))?;

    if page.workspace_id != workspace_id {
        return Err(AppError::NotFound("page not in this workspace".into()));
    }
    Ok(Json(page))
}

/// PUT /workspaces/{workspace_id}/pages/{page_id}
async fn update_page(
    auth: AuthUser,
    State(state): State<Arc<AppState>>,
    Path((workspace_id, page_id)): Path<(Uuid, Uuid)>,
    Json(req): Json<UpdatePageRequest>,
) -> Result<Json<Page>> {
    let pool = require_db(&state)?;
    ws_db::get_member_role(pool, workspace_id, auth.id)
        .await?
        .ok_or_else(|| AppError::Forbidden("not a workspace member".into()))?;

    let page = pages_db::update_page(
        pool,
        page_id,
        req.title.as_deref(),
        req.icon.as_deref(),
        req.cover_url.as_deref(),
    )
    .await?;
    Ok(Json(page))
}

/// DELETE /workspaces/{workspace_id}/pages/{page_id}
async fn delete_page(
    auth: AuthUser,
    State(state): State<Arc<AppState>>,
    Path((workspace_id, page_id)): Path<(Uuid, Uuid)>,
) -> Result<Json<serde_json::Value>> {
    let pool = require_db(&state)?;
    ws_db::get_member_role(pool, workspace_id, auth.id)
        .await?
        .ok_or_else(|| AppError::Forbidden("not a workspace member".into()))?;

    pages_db::delete_page(pool, page_id).await?;
    Ok(Json(serde_json::json!({ "deleted": true })))
}

pub fn routes() -> Router<Arc<AppState>> {
    Router::new()
        .route("/", get(list_pages).post(create_page))
        .route("/{page_id}", get(get_page).put(update_page).delete(delete_page))
}

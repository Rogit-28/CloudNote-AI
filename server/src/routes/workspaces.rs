//! Workspace routes
//!
//! Workspaces are the top-level organizational unit containing documents and settings.

use axum::{
    extract::Path,
    routing::{get, post},
    Json, Router,
};
use serde::{Deserialize, Serialize};
use uuid::Uuid;

use crate::error::{AppError, Result};

#[derive(Debug, Serialize, Deserialize)]
pub struct Workspace {
    pub id: Uuid,
    pub name: String,
    pub description: Option<String>,
    pub created_at: chrono::DateTime<chrono::Utc>,
    pub updated_at: chrono::DateTime<chrono::Utc>,
}

#[derive(Debug, Deserialize)]
pub struct CreateWorkspaceRequest {
    pub name: String,
    pub description: Option<String>,
}

/// List all workspaces (placeholder - will need auth)
async fn list_workspaces() -> Json<Vec<Workspace>> {
    // TODO: Implement with database
    Json(vec![])
}

/// Get a workspace by ID
async fn get_workspace(Path(id): Path<Uuid>) -> Result<Json<Workspace>> {
    // TODO: Implement with database
    Err(AppError::NotFound(format!("Workspace {} not found", id)))
}

/// Create a new workspace
async fn create_workspace(
    Json(req): Json<CreateWorkspaceRequest>,
) -> Result<Json<Workspace>> {
    // TODO: Implement with database
    let now = chrono::Utc::now();
    let workspace = Workspace {
        id: Uuid::new_v4(),
        name: req.name,
        description: req.description,
        created_at: now,
        updated_at: now,
    };
    Ok(Json(workspace))
}

pub fn routes() -> Router {
    Router::new()
        .route("/", get(list_workspaces).post(create_workspace))
        .route("/{id}", get(get_workspace))
}

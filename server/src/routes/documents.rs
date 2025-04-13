//! Document routes — lightweight wrapper kept for backward-compatible listing.

use axum::{
    extract::{Path, State},
    routing::{get, post},
    Json, Router,
};
use serde::{Deserialize, Serialize};
use std::sync::Arc;
use uuid::Uuid;

use crate::error::{AppError, Result};
use crate::AppState;

#[derive(Debug, Serialize, Deserialize)]
pub struct Document {
    pub id: Uuid,
    pub workspace_id: Uuid,
    pub title: String,
    pub content_type: DocumentType,
    pub created_at: chrono::DateTime<chrono::Utc>,
    pub updated_at: chrono::DateTime<chrono::Utc>,
}

#[derive(Debug, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum DocumentType {
    Page,
    Canvas,
    Database,
}

#[derive(Debug, Deserialize)]
pub struct CreateDocumentRequest {
    pub workspace_id: Uuid,
    pub title: String,
    #[serde(default)]
    pub content_type: Option<DocumentType>,
}

async fn list_documents(State(_state): State<Arc<AppState>>) -> Json<Vec<Document>> {
    Json(vec![])
}

async fn get_document(
    State(_state): State<Arc<AppState>>,
    Path(id): Path<Uuid>,
) -> Result<Json<Document>> {
    Err(AppError::NotFound(format!("Document {} not found", id)))
}

async fn create_document(
    State(_state): State<Arc<AppState>>,
    Json(req): Json<CreateDocumentRequest>,
) -> Result<Json<Document>> {
    let now = chrono::Utc::now();
    let document = Document {
        id: Uuid::new_v4(),
        workspace_id: req.workspace_id,
        title: req.title,
        content_type: req.content_type.unwrap_or(DocumentType::Page),
        created_at: now,
        updated_at: now,
    };
    Ok(Json(document))
}

pub fn routes() -> Router<Arc<AppState>> {
    Router::new()
        .route("/", get(list_documents).post(create_document))
        .route("/{id}", get(get_document))
}

//! Document routes
//!
//! Documents are the core content units - pages with blocks, rich text, and embeddings.

use axum::{
    extract::Path,
    routing::{get, post},
    Json, Router,
};
use serde::{Deserialize, Serialize};
use uuid::Uuid;

use crate::error::{AppError, Result};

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

/// List documents (optionally filtered by workspace)
async fn list_documents() -> Json<Vec<Document>> {
    // TODO: Implement with database
    Json(vec![])
}

/// Get a document by ID
async fn get_document(Path(id): Path<Uuid>) -> Result<Json<Document>> {
    // TODO: Implement with database
    Err(AppError::NotFound(format!("Document {} not found", id)))
}

/// Create a new document
async fn create_document(
    Json(req): Json<CreateDocumentRequest>,
) -> Result<Json<Document>> {
    // TODO: Implement with database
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

pub fn routes() -> Router {
    Router::new()
        .route("/", get(list_documents).post(create_document))
        .route("/{id}", get(get_document))
}

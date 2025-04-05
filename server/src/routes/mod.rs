//! API routes module

use axum::{routing::get, Json, Router};
use serde::Serialize;

pub mod documents;
pub mod workspaces;

#[derive(Serialize)]
struct ApiInfo {
    name: &'static str,
    version: &'static str,
    description: &'static str,
}

async fn api_info() -> Json<ApiInfo> {
    Json(ApiInfo {
        name: "CloudNote API",
        version: "v1",
        description: "Collaborative knowledge base with AI capabilities",
    })
}

/// Build the API router with all nested routes
pub fn api_routes() -> Router {
    Router::new()
        .route("/", get(api_info))
        .nest("/workspaces", workspaces::routes())
        .nest("/documents", documents::routes())
}

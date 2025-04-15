//! API routes module

use axum::{routing::get, Json, Router};
use serde::Serialize;
use std::sync::Arc;

pub mod documents;
pub mod pages;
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

/// Build the API router with all nested routes.
pub fn api_routes() -> Router<Arc<crate::AppState>> {
    Router::new()
        .route("/", get(api_info))
        .route("/auth/oauth/{provider}", get(crate::auth::oauth::oauth_redirect))
        .route("/auth/callback/{provider}", get(crate::auth::oauth::oauth_callback))
        .nest("/workspaces", workspaces::routes())
        .nest("/workspaces/{workspace_id}/pages", pages::routes())
        .nest("/documents", documents::routes())
}

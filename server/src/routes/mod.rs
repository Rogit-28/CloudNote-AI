pub mod workspaces;
pub mod documents;
pub mod databases;
pub mod canvas;

use axum::Router;

pub fn api_routes() -> Router<std::sync::Arc<crate::AppState>> {
    Router::new()
        .merge(workspaces::workspace_routes())
        .merge(documents::document_routes())
        .merge(databases::database_routes())
        .merge(canvas::canvas_routes())
}

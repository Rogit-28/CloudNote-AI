use axum::{
    extract::{Path, State},
    routing::{get, post, put, delete},
    Json, Router,
};
use uuid::Uuid;
use crate::error::AppError;
use crate::models::canvas::*;

type AppState = std::sync::Arc<crate::AppState>;

pub fn canvas_routes() -> Router<AppState> {
    Router::new()
        .route("/canvas", post(create_canvas))
        .route("/canvas/{id}", get(get_canvas).put(update_canvas).delete(delete_canvas))
        .route("/canvas/by-page/{page_id}", get(get_canvas_by_page))
}

async fn create_canvas(State(state): State<AppState>, Json(body): Json<CreateCanvasRequest>) -> Result<Json<Canvas>, AppError> {
    let db = state.db.as_ref().ok_or(AppError::Internal("No database".into()))?;
    let canvas = sqlx::query_as::<_, Canvas>(
        r#"INSERT INTO canvases (page_id, title, objects, viewport) VALUES ($1, $2, '[]'::jsonb, '{"x":0,"y":0,"zoom":1}'::jsonb) RETURNING id, page_id, title, objects, viewport, created_at, updated_at"#,
    ).bind(body.page_id).bind(&body.title).fetch_one(db.pool()).await.map_err(|e| AppError::Internal(format!("create canvas: {e}")))?;
    Ok(Json(canvas))
}

async fn get_canvas(State(state): State<AppState>, Path(id): Path<Uuid>) -> Result<Json<Canvas>, AppError> {
    let db = state.db.as_ref().ok_or(AppError::Internal("No database".into()))?;
    let canvas = sqlx::query_as::<_, Canvas>(
        "SELECT id, page_id, title, objects, viewport, created_at, updated_at FROM canvases WHERE id = $1",
    ).bind(id).fetch_optional(db.pool()).await.map_err(|e| AppError::Internal(format!("get canvas: {e}")))?.ok_or(AppError::NotFound)?;
    Ok(Json(canvas))
}

async fn get_canvas_by_page(State(state): State<AppState>, Path(page_id): Path<Uuid>) -> Result<Json<Vec<Canvas>>, AppError> {
    let db = state.db.as_ref().ok_or(AppError::Internal("No database".into()))?;
    let canvases = sqlx::query_as::<_, Canvas>(
        "SELECT id, page_id, title, objects, viewport, created_at, updated_at FROM canvases WHERE page_id = $1",
    ).bind(page_id).fetch_all(db.pool()).await.map_err(|e| AppError::Internal(format!("canvases by page: {e}")))?;
    Ok(Json(canvases))
}

async fn update_canvas(State(state): State<AppState>, Path(id): Path<Uuid>, Json(body): Json<UpdateCanvasRequest>) -> Result<Json<Canvas>, AppError> {
    let db = state.db.as_ref().ok_or(AppError::Internal("No database".into()))?;
    let canvas = sqlx::query_as::<_, Canvas>(
        r#"UPDATE canvases SET title = COALESCE($2, title), objects = COALESCE($3, objects), viewport = COALESCE($4, viewport), updated_at = NOW() WHERE id = $1 RETURNING id, page_id, title, objects, viewport, created_at, updated_at"#,
    ).bind(id).bind(&body.title).bind(&body.objects).bind(&body.viewport).fetch_optional(db.pool()).await.map_err(|e| AppError::Internal(format!("update canvas: {e}")))?.ok_or(AppError::NotFound)?;
    Ok(Json(canvas))
}

async fn delete_canvas(State(state): State<AppState>, Path(id): Path<Uuid>) -> Result<Json<serde_json::Value>, AppError> {
    let db = state.db.as_ref().ok_or(AppError::Internal("No database".into()))?;
    sqlx::query("DELETE FROM canvases WHERE id = $1").bind(id).execute(db.pool()).await.map_err(|e| AppError::Internal(format!("delete canvas: {e}")))?;
    Ok(Json(serde_json::json!({ "deleted": true })))
}

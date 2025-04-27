use axum::{
    extract::{Path, State},
    routing::{delete, get, post, put},
    Json, Router,
};
use uuid::Uuid;

use crate::error::AppError;
use crate::models::database::*;

type AppState = std::sync::Arc<crate::AppState>;

pub fn database_routes() -> Router<AppState> {
    Router::new()
        .route("/databases", post(create_database))
        .route("/databases/{id}", get(get_database).put(update_database).delete(delete_database))
        .route("/databases/{id}/views", get(list_views).post(create_view))
        .route("/databases/{id}/views/{vid}", put(update_view).delete(delete_view))
        .route("/databases/{id}/rows", get(list_rows).post(create_row))
        .route("/databases/{id}/rows/{rid}", put(update_row).delete(delete_row))
}

async fn create_database(
    State(state): State<AppState>,
    Json(body): Json<CreateDatabaseRequest>,
) -> Result<Json<Database>, AppError> {
    let db = state.db.as_ref().ok_or(AppError::Internal("No database".into()))?;
    let props = serde_json::to_value(&body.properties).unwrap_or_default();
    let row = sqlx::query_as::<_, Database>(
        r#"INSERT INTO databases (page_id, title, description, properties)
           VALUES ($1, $2, $3, $4)
           RETURNING id, page_id, title, description, properties, created_at, updated_at"#,
    )
    .bind(body.page_id)
    .bind(&body.title)
    .bind(&body.description)
    .bind(&props)
    .fetch_one(db.pool())
    .await
    .map_err(|e| AppError::Internal(format!("create database: {e}")))?;
    Ok(Json(row))
}

async fn get_database(
    State(state): State<AppState>,
    Path(id): Path<Uuid>,
) -> Result<Json<DatabaseWithViews>, AppError> {
    let db = state.db.as_ref().ok_or(AppError::Internal("No database".into()))?;
    let database = sqlx::query_as::<_, Database>(
        "SELECT id, page_id, title, description, properties, created_at, updated_at FROM databases WHERE id = $1",
    )
    .bind(id)
    .fetch_optional(db.pool())
    .await
    .map_err(|e| AppError::Internal(format!("get database: {e}")))?
    .ok_or(AppError::NotFound)?;
    let views = sqlx::query_as::<_, DatabaseView>(
        "SELECT id, database_id, name, view_type, config, position, created_at, updated_at FROM database_views WHERE database_id = $1 ORDER BY position",
    )
    .bind(id)
    .fetch_all(db.pool())
    .await
    .map_err(|e| AppError::Internal(format!("get views: {e}")))?;
    Ok(Json(DatabaseWithViews { database, views }))
}

async fn update_database(
    State(state): State<AppState>,
    Path(id): Path<Uuid>,
    Json(body): Json<UpdateDatabaseRequest>,
) -> Result<Json<Database>, AppError> {
    let db = state.db.as_ref().ok_or(AppError::Internal("No database".into()))?;
    let props = body.properties.as_ref().map(|p| serde_json::to_value(p).unwrap_or_default());
    let row = sqlx::query_as::<_, Database>(
        r#"UPDATE databases
           SET title = COALESCE($2, title),
               description = COALESCE($3, description),
               properties = COALESCE($4, properties),
               updated_at = NOW()
           WHERE id = $1
           RETURNING id, page_id, title, description, properties, created_at, updated_at"#,
    )
    .bind(id)
    .bind(&body.title)
    .bind(&body.description)
    .bind(&props)
    .fetch_optional(db.pool())
    .await
    .map_err(|e| AppError::Internal(format!("update database: {e}")))?
    .ok_or(AppError::NotFound)?;
    Ok(Json(row))
}

async fn delete_database(
    State(state): State<AppState>,
    Path(id): Path<Uuid>,
) -> Result<Json<serde_json::Value>, AppError> {
    let db = state.db.as_ref().ok_or(AppError::Internal("No database".into()))?;
    sqlx::query("DELETE FROM databases WHERE id = $1")
        .bind(id)
        .execute(db.pool())
        .await
        .map_err(|e| AppError::Internal(format!("delete database: {e}")))?;
    Ok(Json(serde_json::json!({ "deleted": true })))
}

async fn list_views(
    State(state): State<AppState>,
    Path(id): Path<Uuid>,
) -> Result<Json<Vec<DatabaseView>>, AppError> {
    let db = state.db.as_ref().ok_or(AppError::Internal("No database".into()))?;
    let views = sqlx::query_as::<_, DatabaseView>(
        "SELECT id, database_id, name, view_type, config, position, created_at, updated_at FROM database_views WHERE database_id = $1 ORDER BY position",
    )
    .bind(id)
    .fetch_all(db.pool())
    .await
    .map_err(|e| AppError::Internal(format!("list views: {e}")))?;
    Ok(Json(views))
}

async fn create_view(
    State(state): State<AppState>,
    Path(db_id): Path<Uuid>,
    Json(body): Json<CreateViewRequest>,
) -> Result<Json<DatabaseView>, AppError> {
    let db = state.db.as_ref().ok_or(AppError::Internal("No database".into()))?;
    let config = serde_json::to_value(&body.config.unwrap_or_default()).unwrap_or_default();
    let next_pos: (i32,) = sqlx::query_as(
        "SELECT COALESCE(MAX(position), -1) + 1 FROM database_views WHERE database_id = $1",
    )
    .bind(db_id)
    .fetch_one(db.pool())
    .await
    .map_err(|e| AppError::Internal(format!("next pos: {e}")))?;
    let view = sqlx::query_as::<_, DatabaseView>(
        r#"INSERT INTO database_views (database_id, name, view_type, config, position)
           VALUES ($1, $2, $3, $4, $5)
           RETURNING id, database_id, name, view_type, config, position, created_at, updated_at"#,
    )
    .bind(db_id)
    .bind(&body.name)
    .bind(&body.view_type)
    .bind(&config)
    .bind(next_pos.0)
    .fetch_one(db.pool())
    .await
    .map_err(|e| AppError::Internal(format!("create view: {e}")))?;
    Ok(Json(view))
}

async fn update_view(
    State(state): State<AppState>,
    Path((db_id, vid)): Path<(Uuid, Uuid)>,
    Json(body): Json<serde_json::Value>,
) -> Result<Json<DatabaseView>, AppError> {
    let db = state.db.as_ref().ok_or(AppError::Internal("No database".into()))?;
    let name = body.get("name").and_then(|v| v.as_str()).map(String::from);
    let config = body.get("config").cloned();
    let view = sqlx::query_as::<_, DatabaseView>(
        r#"UPDATE database_views
           SET name = COALESCE($3, name),
               config = COALESCE($4, config),
               updated_at = NOW()
           WHERE database_id = $1 AND id = $2
           RETURNING id, database_id, name, view_type, config, position, created_at, updated_at"#,
    )
    .bind(db_id)
    .bind(vid)
    .bind(&name)
    .bind(&config)
    .fetch_optional(db.pool())
    .await
    .map_err(|e| AppError::Internal(format!("update view: {e}")))?
    .ok_or(AppError::NotFound)?;
    Ok(Json(view))
}

async fn delete_view(
    State(state): State<AppState>,
    Path((_db_id, vid)): Path<(Uuid, Uuid)>,
) -> Result<Json<serde_json::Value>, AppError> {
    let db = state.db.as_ref().ok_or(AppError::Internal("No database".into()))?;
    sqlx::query("DELETE FROM database_views WHERE id = $1")
        .bind(vid)
        .execute(db.pool())
        .await
        .map_err(|e| AppError::Internal(format!("delete view: {e}")))?;
    Ok(Json(serde_json::json!({ "deleted": true })))
}

async fn list_rows(
    State(state): State<AppState>,
    Path(db_id): Path<Uuid>,
) -> Result<Json<Vec<DatabaseRow>>, AppError> {
    let db = state.db.as_ref().ok_or(AppError::Internal("No database".into()))?;
    let rows = sqlx::query_as::<_, DatabaseRow>(
        "SELECT id, database_id, cells, position, created_at, updated_at FROM database_rows WHERE database_id = $1 ORDER BY position",
    )
    .bind(db_id)
    .fetch_all(db.pool())
    .await
    .map_err(|e| AppError::Internal(format!("list rows: {e}")))?;
    Ok(Json(rows))
}

async fn create_row(
    State(state): State<AppState>,
    Path(db_id): Path<Uuid>,
    Json(body): Json<CreateRowRequest>,
) -> Result<Json<DatabaseRow>, AppError> {
    let db = state.db.as_ref().ok_or(AppError::Internal("No database".into()))?;
    let next_pos: (i32,) = sqlx::query_as(
        "SELECT COALESCE(MAX(position), -1) + 1 FROM database_rows WHERE database_id = $1",
    )
    .bind(db_id)
    .fetch_one(db.pool())
    .await
    .map_err(|e| AppError::Internal(format!("next row pos: {e}")))?;
    let row = sqlx::query_as::<_, DatabaseRow>(
        r#"INSERT INTO database_rows (database_id, cells, position)
           VALUES ($1, $2, $3)
           RETURNING id, database_id, cells, position, created_at, updated_at"#,
    )
    .bind(db_id)
    .bind(&body.cells)
    .bind(next_pos.0)
    .fetch_one(db.pool())
    .await
    .map_err(|e| AppError::Internal(format!("create row: {e}")))?;
    Ok(Json(row))
}

async fn update_row(
    State(state): State<AppState>,
    Path((db_id, rid)): Path<(Uuid, Uuid)>,
    Json(body): Json<UpdateRowRequest>,
) -> Result<Json<DatabaseRow>, AppError> {
    let db = state.db.as_ref().ok_or(AppError::Internal("No database".into()))?;
    let row = sqlx::query_as::<_, DatabaseRow>(
        r#"UPDATE database_rows
           SET cells = $3, updated_at = NOW()
           WHERE database_id = $1 AND id = $2
           RETURNING id, database_id, cells, position, created_at, updated_at"#,
    )
    .bind(db_id)
    .bind(rid)
    .bind(&body.cells)
    .fetch_optional(db.pool())
    .await
    .map_err(|e| AppError::Internal(format!("update row: {e}")))?
    .ok_or(AppError::NotFound)?;
    Ok(Json(row))
}

async fn delete_row(
    State(state): State<AppState>,
    Path((_db_id, rid)): Path<(Uuid, Uuid)>,
) -> Result<Json<serde_json::Value>, AppError> {
    let db = state.db.as_ref().ok_or(AppError::Internal("No database".into()))?;
    sqlx::query("DELETE FROM database_rows WHERE id = $1")
        .bind(rid)
        .execute(db.pool())
        .await
        .map_err(|e| AppError::Internal(format!("delete row: {e}")))?;
    Ok(Json(serde_json::json!({ "deleted": true })))
}

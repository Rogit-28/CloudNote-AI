//! AI proxy routes for streaming and non-streaming LLM interactions.
//!
//! These routes proxy requests to the Python AI sidecar service,
//! enabling the frontend to interact with AI through the main API.

use axum::{
    body::Body,
    extract::State,
    http::StatusCode,
    response::{IntoResponse, Response, Sse},
    routing::{get, post},
    Json, Router,
};
use futures::stream::Stream;
use reqwest::Client;
use serde::{Deserialize, Serialize};
use std::convert::Infallible;
use std::sync::Arc;
use tokio_stream::StreamExt;

use crate::config::Config;

#[derive(Clone)]
pub struct AiState {
    pub http_client: Client,
    pub sidecar_url: String,
}

#[derive(Debug, Deserialize, Serialize)]
pub struct ChatMessage {
    pub role: String,
    pub content: String,
}

#[derive(Debug, Deserialize)]
pub struct ChatRequest {
    pub messages: Vec<ChatMessage>,
    pub provider: Option<String>,
    pub model: Option<String>,
    pub temperature: Option<f64>,
    pub max_tokens: Option<u32>,
    pub stream: Option<bool>,
    pub workspace_id: Option<String>,
    pub use_rag: Option<bool>,
}

#[derive(Debug, Serialize)]
pub struct ChatResponse {
    pub message: ChatMessage,
    pub provider: String,
    pub model: String,
    pub usage: Option<serde_json::Value>,
    pub sources: Option<Vec<serde_json::Value>>,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct ProviderInfo {
    pub name: String,
    pub display_name: String,
    pub configured: bool,
    pub models: Vec<String>,
}

/// Proxy chat completion to the AI sidecar
async fn chat_completion(
    State(state): State<Arc<AiState>>,
    Json(request): Json<ChatRequest>,
) -> Result<Response, StatusCode> {
    let url = format!("{}/api/v1/chat/completions", state.sidecar_url);

    let is_stream = request.stream.unwrap_or(false);

    let resp = state
        .http_client
        .post(&url)
        .json(&serde_json::json!({
            "messages": request.messages,
            "provider": request.provider,
            "model": request.model,
            "temperature": request.temperature.unwrap_or(0.7),
            "max_tokens": request.max_tokens.unwrap_or(2048),
            "stream": is_stream,
            "workspace_id": request.workspace_id,
            "use_rag": request.use_rag.unwrap_or(false),
        }))
        .send()
        .await
        .map_err(|_| StatusCode::BAD_GATEWAY)?;

    if !resp.status().is_success() {
        let status = StatusCode::from_u16(resp.status().as_u16())
            .unwrap_or(StatusCode::INTERNAL_SERVER_ERROR);
        let body = resp.text().await.unwrap_or_default();
        return Ok((status, body).into_response());
    }

    if is_stream {
        // Forward SSE stream from sidecar
        let byte_stream = resp.bytes_stream();
        let body = Body::from_stream(byte_stream);
        Ok(Response::builder()
            .header("content-type", "text/event-stream")
            .header("cache-control", "no-cache")
            .header("connection", "keep-alive")
            .body(body)
            .unwrap_or_default())
    } else {
        let body = resp.text().await.unwrap_or_default();
        Ok(Response::builder()
            .header("content-type", "application/json")
            .body(Body::from(body))
            .unwrap_or_default())
    }
}

/// List available LLM providers
async fn list_providers(
    State(state): State<Arc<AiState>>,
) -> Result<Json<Vec<ProviderInfo>>, StatusCode> {
    let url = format!("{}/api/v1/providers", state.sidecar_url);

    let resp = state
        .http_client
        .get(&url)
        .send()
        .await
        .map_err(|_| StatusCode::BAD_GATEWAY)?;

    let providers: Vec<ProviderInfo> = resp.json().await.map_err(|_| StatusCode::BAD_GATEWAY)?;
    Ok(Json(providers))
}

/// Search workspace content
async fn search(
    State(state): State<Arc<AiState>>,
    Json(request): Json<serde_json::Value>,
) -> Result<Json<serde_json::Value>, StatusCode> {
    let url = format!("{}/api/v1/search", state.sidecar_url);

    let resp = state
        .http_client
        .post(&url)
        .json(&request)
        .send()
        .await
        .map_err(|_| StatusCode::BAD_GATEWAY)?;

    let result: serde_json::Value = resp.json().await.map_err(|_| StatusCode::BAD_GATEWAY)?;
    Ok(Json(result))
}

/// Build AI routes
pub fn routes(sidecar_url: String) -> Router {
    let state = Arc::new(AiState {
        http_client: Client::new(),
        sidecar_url,
    });

    Router::new()
        .route("/chat/completions", post(chat_completion))
        .route("/providers", get(list_providers))
        .route("/search", post(search))
        .with_state(state)
}

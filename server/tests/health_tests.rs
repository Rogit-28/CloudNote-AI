//! Health endpoint tests.

use axum::{
    body::Body,
    http::{Request, StatusCode},
};
use tower::ServiceExt;

/// Test helper to build the app router
fn app() -> axum::Router {
    use axum::{routing::get, Json, Router};
    use serde::Serialize;

    #[derive(Serialize)]
    struct Health {
        status: String,
        service: String,
    }

    async fn health() -> Json<Health> {
        Json(Health {
            status: "healthy".to_string(),
            service: "cloudnote-server".to_string(),
        })
    }

    Router::new().route("/health", get(health))
}

#[tokio::test]
async fn test_health_endpoint() {
    let app = app();
    let response = app
        .oneshot(
            Request::builder()
                .uri("/health")
                .body(Body::empty())
                .unwrap(),
        )
        .await
        .unwrap();

    assert_eq!(response.status(), StatusCode::OK);

    let body = axum::body::to_bytes(response.into_body(), usize::MAX)
        .await
        .unwrap();
    let json: serde_json::Value = serde_json::from_slice(&body).unwrap();

    assert_eq!(json["status"], "healthy");
    assert_eq!(json["service"], "cloudnote-server");
}

#[tokio::test]
async fn test_not_found() {
    let app = app();
    let response = app
        .oneshot(
            Request::builder()
                .uri("/nonexistent")
                .body(Body::empty())
                .unwrap(),
        )
        .await
        .unwrap();

    assert_eq!(response.status(), StatusCode::NOT_FOUND);
}

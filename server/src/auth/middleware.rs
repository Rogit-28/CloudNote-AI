//! Authentication middleware — extracts and validates JWT from requests.

use axum::{
    extract::{FromRequestParts, State},
    http::{header, request::Parts},
};
use serde::{Deserialize, Serialize};
use std::sync::Arc;
use uuid::Uuid;

use super::jwt;
use crate::error::AppError;
use crate::AppState;

/// Authenticated user extracted from a valid JWT in the Authorization header.
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct AuthUser {
    pub id: Uuid,
    pub email: String,
}

impl<S> FromRequestParts<S> for AuthUser
where
    Arc<AppState>: FromRequestParts<S, Rejection = std::convert::Infallible>,
    S: Send + Sync,
{
    type Rejection = AppError;

    async fn from_request_parts(parts: &mut Parts, state: &S) -> Result<Self, Self::Rejection> {
        let State(app_state) = State::<Arc<AppState>>::from_request_parts(parts, state)
            .await
            .map_err(|_| AppError::Internal("state extraction failed".into()))?;

        let auth_header = parts
            .headers
            .get(header::AUTHORIZATION)
            .and_then(|v| v.to_str().ok())
            .ok_or_else(|| AppError::Unauthorized("missing Authorization header".into()))?;

        let token = auth_header
            .strip_prefix("Bearer ")
            .ok_or_else(|| AppError::Unauthorized("invalid Authorization format".into()))?;

        let secret = app_state
            .config
            .jwt_secret
            .as_deref()
            .unwrap_or("dev-secret-change-me");

        let claims = jwt::validate_token(token, secret)
            .map_err(|e| AppError::Unauthorized(format!("invalid token: {e}")))?;

        Ok(AuthUser {
            id: claims.sub,
            email: claims.email,
        })
    }
}

/// Optional authentication — does not reject unauthenticated requests.
#[derive(Debug, Clone)]
pub struct OptionalAuth(pub Option<AuthUser>);

impl<S> FromRequestParts<S> for OptionalAuth
where
    Arc<AppState>: FromRequestParts<S, Rejection = std::convert::Infallible>,
    S: Send + Sync,
{
    type Rejection = std::convert::Infallible;

    async fn from_request_parts(parts: &mut Parts, state: &S) -> Result<Self, Self::Rejection> {
        Ok(OptionalAuth(
            AuthUser::from_request_parts(parts, state).await.ok(),
        ))
    }
}

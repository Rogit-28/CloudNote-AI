//! OAuth2 flow for Google and GitHub.

use axum::{
    extract::{Path, Query, State},
    response::{IntoResponse, Redirect},
    Json,
};
use oauth2::{
    basic::BasicClient, AuthUrl, AuthorizationCode, ClientId, ClientSecret, CsrfToken,
    RedirectUrl, Scope, TokenResponse, TokenUrl,
};
use serde::{Deserialize, Serialize};
use std::sync::Arc;

use crate::AppState;

/// Supported OAuth providers.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum OAuthProvider {
    Google,
    GitHub,
}

impl OAuthProvider {
    fn from_str(s: &str) -> Option<Self> {
        match s.to_lowercase().as_str() {
            "google" => Some(Self::Google),
            "github" => Some(Self::GitHub),
            _ => None,
        }
    }
}

/// Build an OAuth2 basic client for the given provider.
fn build_client(provider: OAuthProvider, cfg: &crate::config::Config) -> Option<BasicClient> {
    let (client_id, client_secret, auth_url, token_url) = match provider {
        OAuthProvider::Google => (
            std::env::var("GOOGLE_CLIENT_ID").ok()?,
            std::env::var("GOOGLE_CLIENT_SECRET").ok()?,
            "https://accounts.google.com/o/oauth2/v2/auth".to_string(),
            "https://oauth2.googleapis.com/token".to_string(),
        ),
        OAuthProvider::GitHub => (
            std::env::var("GITHUB_CLIENT_ID").ok()?,
            std::env::var("GITHUB_CLIENT_SECRET").ok()?,
            "https://github.com/login/oauth/authorize".to_string(),
            "https://github.com/login/oauth/access_token".to_string(),
        ),
    };

    let redirect_url = format!(
        "http://{}:{}/api/v1/auth/callback/{}",
        cfg.host,
        cfg.port,
        match provider {
            OAuthProvider::Google => "google",
            OAuthProvider::GitHub => "github",
        }
    );

    Some(
        BasicClient::new(
            ClientId::new(client_id),
            Some(ClientSecret::new(client_secret)),
            AuthUrl::new(auth_url).ok()?,
            Some(TokenUrl::new(token_url).ok()?),
        )
        .set_redirect_uri(RedirectUrl::new(redirect_url).ok()?),
    )
}

/// GET /auth/oauth/{provider} — redirect user to OAuth provider.
pub async fn oauth_redirect(
    Path(provider_name): Path<String>,
    State(state): State<Arc<AppState>>,
) -> impl IntoResponse {
    let provider = match OAuthProvider::from_str(&provider_name) {
        Some(p) => p,
        None => return Redirect::to("/login?error=unsupported_provider").into_response(),
    };

    let client = match build_client(provider, &state.config) {
        Some(c) => c,
        None => return Redirect::to("/login?error=provider_not_configured").into_response(),
    };

    let scopes = match provider {
        OAuthProvider::Google => vec!["openid", "email", "profile"],
        OAuthProvider::GitHub => vec!["read:user", "user:email"],
    };

    let mut auth_req = client.authorize_url(CsrfToken::new_random);
    for scope in scopes {
        auth_req = auth_req.add_scope(Scope::new(scope.to_string()));
    }

    let (auth_url, _csrf_token) = auth_req.url();
    Redirect::to(auth_url.as_str()).into_response()
}

#[derive(Debug, Deserialize)]
pub struct CallbackQuery {
    pub code: String,
    pub state: Option<String>,
}

#[derive(Debug, Serialize)]
pub struct AuthResponse {
    pub token: String,
    pub user: crate::db::models::User,
}

/// GET /auth/callback/{provider} — handle OAuth callback, issue JWT.
pub async fn oauth_callback(
    Path(provider_name): Path<String>,
    Query(query): Query<CallbackQuery>,
    State(state): State<Arc<AppState>>,
) -> Result<Json<AuthResponse>, crate::error::AppError> {
    let provider = OAuthProvider::from_str(&provider_name)
        .ok_or_else(|| crate::error::AppError::BadRequest("unsupported provider".into()))?;

    let client = build_client(provider, &state.config)
        .ok_or_else(|| crate::error::AppError::Internal("provider not configured".into()))?;

    // Exchange authorization code for access token.
    let http_client = reqwest::Client::new();
    let token_result = client
        .exchange_code(AuthorizationCode::new(query.code))
        .request_async(|req| {
            let client = http_client.clone();
            async move {
                let mut builder = client.request(req.method, req.url.as_str());
                for (name, value) in &req.headers {
                    builder = builder.header(name.as_str(), value.as_bytes());
                }
                builder = builder.body(req.body);
                let resp = builder.send().await.map_err(|e| {
                    oauth2::HttpClientError::Other(format!("request failed: {e}"))
                })?;
                let status = resp.status();
                let headers = resp.headers().clone();
                let body = resp.bytes().await.map_err(|e| {
                    oauth2::HttpClientError::Other(format!("body read failed: {e}"))
                })?;
                Ok(oauth2::HttpResponse {
                    status_code: status,
                    headers,
                    body: body.to_vec(),
                })
            }
        })
        .await
        .map_err(|e| crate::error::AppError::Internal(format!("token exchange failed: {e}")))?;

    let access_token = token_result.access_token().secret().to_string();

    // Fetch user profile from provider.
    let (email, name, avatar_url, oauth_id) =
        fetch_user_profile(provider, &access_token).await?;

    // Look up or create user in database.
    let pool = state
        .db
        .as_ref()
        .ok_or_else(|| crate::error::AppError::Internal("database not available".into()))?
        .pool();

    let provider_str = match provider {
        OAuthProvider::Google => "google",
        OAuthProvider::GitHub => "github",
    };

    let user = match crate::db::users::find_by_oauth(pool, provider_str, &oauth_id).await? {
        Some(u) => u,
        None => {
            crate::db::users::create_user(
                pool,
                &email,
                name.as_deref(),
                avatar_url.as_deref(),
                Some(provider_str),
                Some(&oauth_id),
            )
            .await?
        }
    };

    let secret = state
        .config
        .jwt_secret
        .as_deref()
        .unwrap_or("dev-secret-change-me");

    let token = crate::auth::jwt::create_token(user.id, &user.email, secret)
        .map_err(|e| crate::error::AppError::Internal(format!("JWT error: {e}")))?;

    Ok(Json(AuthResponse { token, user }))
}

/// Fetch the user's email, name, avatar, and provider ID from the OAuth provider API.
async fn fetch_user_profile(
    provider: OAuthProvider,
    access_token: &str,
) -> Result<(String, Option<String>, Option<String>, String), crate::error::AppError> {
    let client = reqwest::Client::new();

    match provider {
        OAuthProvider::Google => {
            #[derive(Deserialize)]
            struct GoogleUser {
                sub: String,
                email: String,
                name: Option<String>,
                picture: Option<String>,
            }
            let resp: GoogleUser = client
                .get("https://openidconnect.googleapis.com/v1/userinfo")
                .bearer_auth(access_token)
                .send()
                .await
                .map_err(|e| crate::error::AppError::Internal(format!("google api: {e}")))?
                .json()
                .await
                .map_err(|e| crate::error::AppError::Internal(format!("google json: {e}")))?;
            Ok((resp.email, resp.name, resp.picture, resp.sub))
        }
        OAuthProvider::GitHub => {
            #[derive(Deserialize)]
            struct GithubUser {
                id: i64,
                login: String,
                name: Option<String>,
                avatar_url: Option<String>,
            }
            #[derive(Deserialize)]
            struct GithubEmail {
                email: String,
                primary: bool,
            }
            let user: GithubUser = client
                .get("https://api.github.com/user")
                .bearer_auth(access_token)
                .header("User-Agent", "CloudNote-AI")
                .send()
                .await
                .map_err(|e| crate::error::AppError::Internal(format!("github api: {e}")))?
                .json()
                .await
                .map_err(|e| crate::error::AppError::Internal(format!("github json: {e}")))?;

            let emails: Vec<GithubEmail> = client
                .get("https://api.github.com/user/emails")
                .bearer_auth(access_token)
                .header("User-Agent", "CloudNote-AI")
                .send()
                .await
                .map_err(|e| crate::error::AppError::Internal(format!("github emails: {e}")))?
                .json()
                .await
                .map_err(|e| {
                    crate::error::AppError::Internal(format!("github emails json: {e}"))
                })?;

            let email = emails
                .into_iter()
                .find(|e| e.primary)
                .map(|e| e.email)
                .unwrap_or_else(|| format!("{}@users.noreply.github.com", user.login));

            Ok((
                email,
                user.name.or(Some(user.login)),
                user.avatar_url,
                user.id.to_string(),
            ))
        }
    }
}

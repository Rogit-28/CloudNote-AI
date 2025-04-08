//! User data-access layer.

use sqlx::PgPool;
use uuid::Uuid;

use super::models::User;

/// Find a user by primary key.
pub async fn find_by_id(pool: &PgPool, id: Uuid) -> Result<Option<User>, sqlx::Error> {
    sqlx::query_as::<_, User>("SELECT * FROM users WHERE id = $1")
        .bind(id)
        .fetch_optional(pool)
        .await
}

/// Find a user by email address.
pub async fn find_by_email(pool: &PgPool, email: &str) -> Result<Option<User>, sqlx::Error> {
    sqlx::query_as::<_, User>("SELECT * FROM users WHERE email = $1")
        .bind(email)
        .fetch_optional(pool)
        .await
}

/// Find a user by OAuth provider and provider-specific ID.
pub async fn find_by_oauth(
    pool: &PgPool,
    provider: &str,
    oauth_id: &str,
) -> Result<Option<User>, sqlx::Error> {
    sqlx::query_as::<_, User>(
        "SELECT * FROM users WHERE oauth_provider = $1 AND oauth_id = $2",
    )
    .bind(provider)
    .bind(oauth_id)
    .fetch_optional(pool)
    .await
}

/// Insert a new user and return the created row.
pub async fn create_user(
    pool: &PgPool,
    email: &str,
    name: Option<&str>,
    avatar_url: Option<&str>,
    oauth_provider: Option<&str>,
    oauth_id: Option<&str>,
) -> Result<User, sqlx::Error> {
    sqlx::query_as::<_, User>(
        r#"INSERT INTO users (email, name, avatar_url, oauth_provider, oauth_id)
           VALUES ($1, $2, $3, $4, $5)
           RETURNING *"#,
    )
    .bind(email)
    .bind(name)
    .bind(avatar_url)
    .bind(oauth_provider)
    .bind(oauth_id)
    .fetch_one(pool)
    .await
}

/// Update mutable profile fields for a user.
pub async fn update_user(
    pool: &PgPool,
    id: Uuid,
    name: Option<&str>,
    avatar_url: Option<&str>,
) -> Result<User, sqlx::Error> {
    sqlx::query_as::<_, User>(
        r#"UPDATE users
           SET name = COALESCE($2, name),
               avatar_url = COALESCE($3, avatar_url),
               updated_at = NOW()
           WHERE id = $1
           RETURNING *"#,
    )
    .bind(id)
    .bind(name)
    .bind(avatar_url)
    .fetch_one(pool)
    .await
}

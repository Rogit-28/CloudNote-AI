//! Database layer — connection management and data access.

pub mod models;
pub mod users;
pub mod workspaces;
pub mod pages;
pub mod yjs;

use sqlx::postgres::{PgPool, PgPoolOptions};
use std::time::Duration;

/// Wrapper around the PostgreSQL connection pool.
#[derive(Clone)]
pub struct Database {
    pool: PgPool,
}

impl Database {
    /// Create a new database connection pool.
    pub async fn connect(database_url: &str) -> Result<Self, sqlx::Error> {
        let pool = PgPoolOptions::new()
            .max_connections(20)
            .min_connections(2)
            .acquire_timeout(Duration::from_secs(5))
            .idle_timeout(Duration::from_secs(600))
            .connect(database_url)
            .await?;

        tracing::info!("Connected to PostgreSQL (pool max=20)");
        Ok(Self { pool })
    }

    /// Run pending migrations.
    pub async fn run_migrations(&self) -> Result<(), sqlx::Error> {
        sqlx::migrate!("./migrations").run(&self.pool).await.map_err(|e| {
            tracing::error!("Migration failed: {e}");
            sqlx::Error::Protocol(format!("migration error: {e}"))
        })
    }

    /// Get a reference to the underlying connection pool.
    pub fn pool(&self) -> &PgPool {
        &self.pool
    }
}

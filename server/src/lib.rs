//! CloudNote Server Library
//!
//! Core server functionality for the CloudNote AI collaborative knowledge base.

pub mod config;
pub mod error;
pub mod routes;

// Re-exports for convenience
pub use config::Config;
pub use error::{AppError, Result};

//! CloudNote Server Library
//!
//! Core server functionality for the CloudNote AI collaborative knowledge base.

pub mod auth;
pub mod config;
pub mod db;
pub mod error;
pub mod routes;
pub mod yjs;

pub use config::Config;
pub use error::{AppError, Result};

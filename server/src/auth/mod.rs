//! Authentication module — OAuth, JWT, and middleware.

pub mod jwt;
pub mod middleware;
pub mod oauth;

pub use jwt::{create_token, validate_token, Claims};
pub use middleware::AuthUser;

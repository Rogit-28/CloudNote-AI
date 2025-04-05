//! Application configuration

use serde::Deserialize;

#[derive(Debug, Deserialize, Clone)]
pub struct Config {
    /// Server host
    #[serde(default = "default_host")]
    pub host: String,

    /// Server port
    #[serde(default = "default_port")]
    pub port: u16,

    /// Database URL
    pub database_url: Option<String>,

    /// AI sidecar URL
    #[serde(default = "default_ai_sidecar_url")]
    pub ai_sidecar_url: String,

    /// JWT secret for authentication
    pub jwt_secret: Option<String>,
}

fn default_host() -> String {
    "0.0.0.0".to_string()
}

fn default_port() -> u16 {
    3001
}

fn default_ai_sidecar_url() -> String {
    "http://localhost:3002".to_string()
}

impl Config {
    /// Load configuration from environment variables
    pub fn from_env() -> Result<Self, config::ConfigError> {
        config::Config::builder()
            .add_source(config::Environment::default())
            .build()?
            .try_deserialize()
    }
}

impl Default for Config {
    fn default() -> Self {
        Self {
            host: default_host(),
            port: default_port(),
            database_url: None,
            ai_sidecar_url: default_ai_sidecar_url(),
            jwt_secret: None,
        }
    }
}

//! Workspace-related tests.

use serde::{Deserialize, Serialize};
use uuid::Uuid;

#[derive(Debug, Serialize, Deserialize)]
struct Workspace {
    id: String,
    name: String,
    slug: String,
    owner_id: String,
}

#[test]
fn test_workspace_creation() {
    let workspace = Workspace {
        id: Uuid::new_v4().to_string(),
        name: "Test Workspace".to_string(),
        slug: "test-workspace".to_string(),
        owner_id: Uuid::new_v4().to_string(),
    };

    assert!(!workspace.id.is_empty());
    assert_eq!(workspace.name, "Test Workspace");
    assert_eq!(workspace.slug, "test-workspace");
}

#[test]
fn test_slug_generation() {
    fn slugify(name: &str) -> String {
        name.to_lowercase()
            .chars()
            .map(|c| if c.is_alphanumeric() { c } else { '-' })
            .collect::<String>()
            .trim_matches('-')
            .to_string()
    }

    assert_eq!(slugify("My Workspace"), "my-workspace");
    assert_eq!(slugify("Test 123!"), "test-123-");
    assert_eq!(slugify("hello"), "hello");
}

#[test]
fn test_uuid_format() {
    let id = Uuid::new_v4();
    let id_str = id.to_string();

    assert_eq!(id_str.len(), 36); // UUID v4 string length
    assert_eq!(id_str.chars().filter(|c| *c == '-').count(), 4);

    let parsed = Uuid::parse_str(&id_str);
    assert!(parsed.is_ok());
}

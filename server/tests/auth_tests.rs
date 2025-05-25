//! Authentication tests.

use jsonwebtoken::{encode, decode, Header, Validation, EncodingKey, DecodingKey};
use serde::{Deserialize, Serialize};

#[derive(Debug, Serialize, Deserialize, PartialEq)]
struct Claims {
    sub: String,
    exp: usize,
    iat: usize,
}

#[test]
fn test_jwt_roundtrip() {
    let secret = "test-secret-key";
    let now = chrono::Utc::now().timestamp() as usize;

    let claims = Claims {
        sub: "user-123".to_string(),
        exp: now + 3600,
        iat: now,
    };

    let token = encode(
        &Header::default(),
        &claims,
        &EncodingKey::from_secret(secret.as_bytes()),
    )
    .expect("Failed to encode JWT");

    let decoded = decode::<Claims>(
        &token,
        &DecodingKey::from_secret(secret.as_bytes()),
        &Validation::default(),
    )
    .expect("Failed to decode JWT");

    assert_eq!(decoded.claims.sub, "user-123");
}

#[test]
fn test_jwt_expired_token() {
    let secret = "test-secret-key";
    let now = chrono::Utc::now().timestamp() as usize;

    let claims = Claims {
        sub: "user-123".to_string(),
        exp: now - 3600, // expired 1 hour ago
        iat: now - 7200,
    };

    let token = encode(
        &Header::default(),
        &claims,
        &EncodingKey::from_secret(secret.as_bytes()),
    )
    .expect("Failed to encode JWT");

    let result = decode::<Claims>(
        &token,
        &DecodingKey::from_secret(secret.as_bytes()),
        &Validation::default(),
    );

    assert!(result.is_err(), "Expired token should fail validation");
}

#[test]
fn test_jwt_invalid_secret() {
    let now = chrono::Utc::now().timestamp() as usize;

    let claims = Claims {
        sub: "user-123".to_string(),
        exp: now + 3600,
        iat: now,
    };

    let token = encode(
        &Header::default(),
        &claims,
        &EncodingKey::from_secret(b"secret-1"),
    )
    .unwrap();

    let result = decode::<Claims>(
        &token,
        &DecodingKey::from_secret(b"secret-2"),
        &Validation::default(),
    );

    assert!(result.is_err(), "Wrong secret should fail validation");
}

#[test]
fn test_password_hashing() {
    use argon2::{
        password_hash::{rand_core::OsRng, PasswordHash, PasswordHasher, PasswordVerifier, SaltString},
        Argon2,
    };

    let password = "secure-password-123";
    let salt = SaltString::generate(&mut OsRng);

    let argon2 = Argon2::default();
    let hash = argon2
        .hash_password(password.as_bytes(), &salt)
        .expect("Failed to hash password")
        .to_string();

    let parsed_hash = PasswordHash::new(&hash).expect("Failed to parse hash");
    assert!(
        argon2.verify_password(password.as_bytes(), &parsed_hash).is_ok(),
        "Password verification should succeed"
    );

    assert!(
        argon2.verify_password(b"wrong-password", &parsed_hash).is_err(),
        "Wrong password should fail verification"
    );
}

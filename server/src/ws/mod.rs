//! WebSocket module for real-time document collaboration

pub mod handler;
pub mod presence;
pub mod room;
pub mod sync;

pub use handler::ws_handler;
pub use room::RoomManager;
pub use sync::DocumentSync;

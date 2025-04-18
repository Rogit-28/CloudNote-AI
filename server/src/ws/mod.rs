//! WebSocket module for real-time document collaboration

pub mod handler;
pub mod room;
pub mod sync;
pub mod presence;

pub use handler::ws_handler;
pub use room::RoomManager;

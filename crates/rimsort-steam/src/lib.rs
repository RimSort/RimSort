//! Talks to the running Steam client through the Steamworks SDK.
//!
//! This is plain Rust with no Python dependency, like `rimsort-core`, but in
//! its own crate because it links Valve's `libsteam_api` and needs a little
//! unsafe code. All of that is in `app_dependencies`, which is split so that
//! Miri can check everything except the calls into Steam (`just rust-miri`).

#![deny(
    unsafe_code,
    unsafe_op_in_unsafe_fn,
    clippy::undocumented_unsafe_blocks,
    clippy::multiple_unsafe_ops_per_block
)]

mod app_dependencies;
mod client;
mod clock;
pub mod subscriptions;

pub use app_dependencies::QueryError;
pub use client::{InitError, SteamClient};

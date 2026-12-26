//! RimSort logic implemented in Rust.
//!
//! This crate is plain Rust with no Python dependency, so it can be unit tested
//! and benchmarked on its own. Python reaches it through the `rimsort-native`
//! bindings crate. Modules follow the `app/` area they replace.

#![forbid(unsafe_code)]

pub mod clock;
pub mod fs;
pub mod sort;
pub mod subscriptions;

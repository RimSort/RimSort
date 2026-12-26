//! Python bindings for `rimsort-core`, built as the `rimsort_native._native` module.
//!
//! Keep this crate thin: convert arguments, release the GIL around the work,
//! and call into `rimsort-core`. Every function exported here must also be
//! declared in `crates/python/rimsort_native/_native.pyi` and re-exported
//! from the public `rimsort_native.<area>` submodule for its `rimsort-core` module.

use pyo3::prelude::*;

/// Python module `rimsort_native._native`.
#[pymodule]
mod _native {}

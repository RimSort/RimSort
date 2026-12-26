//! Python bindings for `rimsort-core`, built as the `rimsort_native._native` module.
//!
//! Keep this crate thin: convert arguments, release the GIL around the work,
//! and call into `rimsort-core`. Every function exported here must also be
//! declared in `crates/python/rimsort_native/_native.pyi` and re-exported
//! from the public `rimsort_native.<area>` submodule for its `rimsort-core` module.

use std::path::PathBuf;

use pyo3::prelude::*;

/// Python module `rimsort_native._native`.
#[pymodule]
mod _native {
    use super::*;

    /// Return the total size in bytes of all files under ``path``.
    #[pyfunction]
    fn dir_size(py: Python<'_>, path: PathBuf) -> u64 {
        py.detach(|| rimsort_core::fs::dir_size(&path))
    }
}

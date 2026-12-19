//! Python bindings for `rimsort-core`, built as the `rimsort_native` module.
//!
//! Keep this crate thin: convert arguments, release the GIL around the work,
//! and call into `rimsort-core`. Every function exported here must also be
//! declared in `crates/rimsort_native.pyi`.

use std::path::PathBuf;

use pyo3::prelude::*;

/// Python module `rimsort_native`.
#[pymodule]
mod rimsort_native {
    use super::*;

    /// Return the total size in bytes of all files under ``path``.
    #[pyfunction]
    fn dir_size(py: Python<'_>, path: PathBuf) -> u64 {
        py.detach(|| rimsort_core::fs::dir_size(&path))
    }
}

//! Bindings for `rimsort_core::fs`.

use std::path::PathBuf;

use pyo3::prelude::*;

/// Return the total size in bytes of all files under ``path``.
#[pyfunction]
pub fn dir_size(py: Python<'_>, path: PathBuf) -> u64 {
    py.detach(|| rimsort_core::fs::dir_size(&path))
}

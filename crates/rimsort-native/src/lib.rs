//! Python bindings for `rimsort-core`, built as the `rimsort_native._native` module.
//!
//! Keep this crate thin: convert arguments, release the GIL around the work,
//! and call into `rimsort-core`. Every function exported here must also be
//! declared in `crates/python/rimsort_native/_native.pyi` and re-exported
//! from the public `rimsort_native.<area>` submodule for its `rimsort-core` module.

use std::collections::{HashMap, HashSet};
use std::path::PathBuf;

use pyo3::create_exception;
use pyo3::exceptions::PyValueError;
use pyo3::prelude::*;

create_exception!(
    rimsort_native._native,
    CircularDependencyError,
    PyValueError,
    "The dependency graph has a cycle, so it cannot be sorted."
);

/// Python module `rimsort_native._native`.
#[pymodule]
mod _native {
    use super::*;

    /// Return the total size in bytes of all files under ``path``.
    #[pyfunction]
    fn dir_size(py: Python<'_>, path: PathBuf) -> u64 {
        py.detach(|| rimsort_core::fs::dir_size(&path))
    }

    #[pymodule_export]
    use super::CircularDependencyError;

    /// Group the items of a dependency graph into topological levels.
    #[pyfunction]
    fn topo_levels(
        py: Python<'_>,
        graph: HashMap<String, HashSet<String>>,
    ) -> PyResult<Vec<Vec<String>>> {
        py.detach(|| rimsort_core::sort::topo_levels(&graph))
            .map_err(|e| CircularDependencyError::new_err(e.to_string()))
    }

    /// Return one dependency cycle per group of items that depend on each other.
    #[pyfunction]
    fn find_cycles(py: Python<'_>, graph: HashMap<String, HashSet<String>>) -> Vec<Vec<String>> {
        py.detach(|| rimsort_core::sort::find_cycles(&graph))
    }
}

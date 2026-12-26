//! Bindings for `rimsort_core::sort`.

use std::collections::{HashMap, HashSet};

use pyo3::create_exception;
use pyo3::exceptions::PyValueError;
use pyo3::prelude::*;

create_exception!(
    rimsort_native._native,
    CircularDependencyError,
    PyValueError,
    "The dependency graph has a cycle, so it cannot be sorted."
);

/// Group the items of a dependency graph into topological levels.
#[pyfunction]
pub fn topo_levels(
    py: Python<'_>,
    graph: HashMap<String, HashSet<String>>,
) -> PyResult<Vec<Vec<String>>> {
    py.detach(|| rimsort_core::sort::topo_levels(&graph))
        .map_err(|e| CircularDependencyError::new_err(e.to_string()))
}

/// Return one dependency cycle per group of items that depend on each other.
#[pyfunction]
pub fn find_cycles(py: Python<'_>, graph: HashMap<String, HashSet<String>>) -> Vec<Vec<String>> {
    py.detach(|| rimsort_core::sort::find_cycles(&graph))
}

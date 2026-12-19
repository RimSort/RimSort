//! Python bindings for `rimsort-core`, built as the `rimsort_native` module.
//!
//! Keep this crate thin: convert arguments, release the GIL around the work,
//! and call into `rimsort-core`. Every function exported here must also be
//! declared in `crates/rimsort_native.pyi`.

use pyo3::prelude::*;

/// Python module `rimsort_native`.
#[pymodule]
mod rimsort_native {}

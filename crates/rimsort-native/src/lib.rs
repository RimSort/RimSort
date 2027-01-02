//! Python bindings for `rimsort-core` and `rimsort-steam`, built as the `rimsort_native._native` module.
//!
//! Keep this crate thin: convert arguments, release the GIL around the work,
//! and call into the other crates. Every function exported here must also be
//! declared in `crates/python/rimsort_native/_native.pyi` and re-exported
//! from the public `rimsort_native.<area>` submodule.

use pyo3::prelude::*;

mod fs;
mod sort;
mod steam;

/// Python module `rimsort_native._native`.
#[pymodule]
mod _native {
    #[pymodule_export]
    use crate::fs::dir_size;
    #[pymodule_export]
    use crate::sort::{CircularDependencyError, find_cycles, topo_levels};
    #[pymodule_export]
    use crate::steam::{
        PySteamClient, SteamError, SteamInitError, forget_resubscribes, unfinished_resubscribes,
    };
}

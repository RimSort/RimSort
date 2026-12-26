//! Python bindings for `rimsort-core` and `rimsort-steam`, built as the `rimsort_native._native` module.
//!
//! Keep this crate thin: convert arguments, release the GIL around the work,
//! and call into the other crates. Every function exported here must also be
//! declared in `crates/python/rimsort_native/_native.pyi` and re-exported
//! from the public `rimsort_native.<area>` submodule.

use std::collections::{HashMap, HashSet};
use std::path::PathBuf;
use std::sync::{Mutex, TryLockError};
use std::time::Duration;

use pyo3::create_exception;
use pyo3::exceptions::{PyRuntimeError, PyValueError};
use pyo3::prelude::*;
use rimsort_steam::subscriptions::{Action, Event, Operation, Outcome};

create_exception!(
    rimsort_native._native,
    CircularDependencyError,
    PyValueError,
    "The dependency graph has a cycle, so it cannot be sorted."
);

create_exception!(
    rimsort_native._native,
    SteamError,
    PyRuntimeError,
    "A request to the Steam client failed."
);

create_exception!(
    rimsort_native._native,
    SteamInitError,
    SteamError,
    "The Steamworks API could not be initialised."
);

/// An operation, Workshop item and error message, if any.
type PyOutcome = (&'static str, u64, Option<String>);

fn operation_name(operation: Operation) -> &'static str {
    match operation {
        Operation::Subscribe => "subscribe",
        Operation::Unsubscribe => "unsubscribe",
        Operation::Download => "download",
    }
}

fn py_outcome(outcome: &Outcome) -> PyOutcome {
    (
        operation_name(outcome.operation),
        outcome.id,
        outcome.result.as_ref().err().map(ToString::to_string),
    )
}

/// A connection to the running Steam client.
#[pyclass(module = "rimsort_native._native", name = "SteamClient", frozen)]
struct PySteamClient(Mutex<Option<rimsort_steam::SteamClient>>);

impl PySteamClient {
    /// Run `f` on the client without the GIL. Fails rather than waits if the
    /// client is in use, so that an `on_event` callback cannot deadlock on it.
    fn with<T: Send>(
        &self,
        py: Python<'_>,
        f: impl FnOnce(&mut Option<rimsort_steam::SteamClient>) -> PyResult<T> + Send,
    ) -> PyResult<T> {
        py.detach(|| match self.0.try_lock() {
            Ok(mut client) => f(&mut client),
            Err(TryLockError::Poisoned(error)) => f(&mut error.into_inner()),
            Err(TryLockError::WouldBlock) => Err(SteamError::new_err("the client is in use")),
        })
    }
}

fn connected(client: &Option<rimsort_steam::SteamClient>) -> PyResult<&rimsort_steam::SteamClient> {
    client
        .as_ref()
        .ok_or_else(|| SteamError::new_err("the client was shut down"))
}

#[pymethods]
impl PySteamClient {
    #[new]
    fn new(py: Python<'_>) -> PyResult<Self> {
        py.detach(rimsort_steam::SteamClient::connect)
            .map(|client| Self(Mutex::new(Some(client))))
            .map_err(|e| SteamInitError::new_err(e.to_string()))
    }

    /// Subscribe to, unsubscribe from or resubscribe to Workshop items.
    fn run_subscriptions(
        &self,
        py: Python<'_>,
        action: &str,
        ids: Vec<u64>,
        on_event: Py<PyAny>,
    ) -> PyResult<Vec<PyOutcome>> {
        let action = match action {
            "subscribe" => Action::Subscribe,
            "unsubscribe" => Action::Unsubscribe,
            "resubscribe" => Action::Resubscribe,
            _ => return Err(PyValueError::new_err(format!("invalid action {action:?}"))),
        };
        self.with(py, |client| {
            // Stopping halfway could leave items unsubscribed, so a failing
            // callback only stops further reports until the work is done.
            let mut callback = Ok(());
            let outcomes = connected(client)?.run_subscriptions(action, &ids, |event| {
                if callback.is_ok() {
                    let (kind, (operation, id, error)) = match event {
                        Event::Requested(operation, id) => {
                            ("requested", (operation_name(operation), id, None))
                        }
                        Event::Finished(outcome) => ("finished", py_outcome(outcome)),
                    };
                    callback = Python::attach(|py| {
                        on_event.call1(py, (kind, operation, id, error)).map(drop)
                    });
                }
            });
            callback?;
            Ok(outcomes.iter().map(py_outcome).collect())
        })
    }

    /// Return the IDs of the apps that a Workshop item requires.
    fn app_dependencies(
        &self,
        py: Python<'_>,
        id: u64,
        timeout: Duration,
        poll_interval: Duration,
    ) -> PyResult<Vec<u32>> {
        self.with(py, |client| {
            connected(client)?
                .app_dependencies(id, timeout, poll_interval)
                .map_err(|e| SteamError::new_err(e.to_string()))
        })
    }

    /// Disconnect from Steam.
    fn shutdown(&self, py: Python<'_>) -> PyResult<()> {
        self.with(py, |client| {
            client.take();
            Ok(())
        })
    }
}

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
    use super::{CircularDependencyError, PySteamClient, SteamError, SteamInitError};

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

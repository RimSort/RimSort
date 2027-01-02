//! Bindings for `rimsort_steam` and `rimsort_core::subscriptions`.

use std::cell::RefCell;
use std::num::NonZeroUsize;
use std::ops::ControlFlow;
use std::path::PathBuf;
use std::sync::{Mutex, TryLockError};
use std::time::Duration;

use pyo3::create_exception;
use pyo3::exceptions::{PyRuntimeError, PyValueError};
use pyo3::prelude::*;
use rimsort_core::clock::SystemClock;
use rimsort_core::subscriptions::{self, Action, Cleanup, Event, Journal, Operation, Outcome};
use rimsort_steam::{QueryEvent, QueryOptions};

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
        Operation::Delete => "delete",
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

/// Return the items to resubscribe to again, and forget the others.
#[pyfunction]
#[pyo3(signature = (journal, workshop_folder, keep_extension=None))]
pub fn unfinished_resubscribes(
    py: Python<'_>,
    journal: PathBuf,
    workshop_folder: PathBuf,
    keep_extension: Option<String>,
) -> PyResult<Vec<u64>> {
    let cleanup = Cleanup {
        workshop_folder,
        keep_extension,
    };
    Ok(py.detach(|| Journal::new(journal).unfinished(&cleanup))?)
}

/// Forget that resubscribing to items did not finish.
#[pyfunction]
pub fn forget_resubscribes(py: Python<'_>, journal: PathBuf, ids: Vec<u64>) -> PyResult<()> {
    Ok(py.detach(|| Journal::new(journal).forget(&ids))?)
}

/// A connection to the running Steam client.
#[pyclass(module = "rimsort_native._native", name = "SteamClient", frozen)]
pub struct PySteamClient(Mutex<Option<rimsort_steam::SteamClient>>);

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
    #[pyo3(signature = (action, ids, on_event, on_progress, should_stop, *, delete_from=None, keep_extension=None, journal=None))]
    #[allow(clippy::too_many_arguments)]
    fn run_subscriptions(
        &self,
        py: Python<'_>,
        action: &str,
        ids: Vec<u64>,
        on_event: Py<PyAny>,
        on_progress: Py<PyAny>,
        should_stop: Py<PyAny>,
        delete_from: Option<PathBuf>,
        keep_extension: Option<String>,
        journal: Option<PathBuf>,
    ) -> PyResult<Vec<PyOutcome>> {
        let cleanup = delete_from.map(|workshop_folder| Cleanup {
            workshop_folder,
            keep_extension,
        });
        let journal = journal.map(Journal::new);
        let action = match action {
            "subscribe" => Action::Subscribe,
            "unsubscribe" => Action::Unsubscribe,
            "resubscribe" => Action::Resubscribe {
                cleanup: cleanup.as_ref(),
                journal: journal.as_ref(),
            },
            _ => return Err(PyValueError::new_err(format!("invalid action {action:?}"))),
        };
        self.with(py, |client| {
            // Stopping halfway could leave items unsubscribed, so a failing
            // callback only stops further reports until the work is done.
            let callback = RefCell::new(Ok(()));
            let client = connected(client)?;
            let on_event = |event: Event<'_>| {
                if callback.borrow().is_err() {
                    return;
                }
                let report = |kind, (operation, id, error): PyOutcome| {
                    Python::attach(|py| on_event.call1(py, (kind, operation, id, error)))
                };
                let result = match event {
                    Event::Requested(operation, id) => {
                        report("requested", (operation_name(operation), id, None))
                    }
                    Event::Progressed {
                        id,
                        downloaded,
                        total,
                    } => Python::attach(|py| on_progress.call1(py, (id, downloaded, total))),
                    Event::Finished(outcome) => report("finished", py_outcome(outcome)),
                };
                *callback.borrow_mut() = result.map(drop);
            };
            let should_stop = || {
                callback.borrow().is_err()
                    || Python::attach(|py| should_stop.call0(py)?.extract::<bool>(py))
                        .unwrap_or_else(|error| {
                            *callback.borrow_mut() = Err(error);
                            true
                        })
            };
            let clock = SystemClock::new();
            let outcomes = subscriptions::run(client, &clock, action, &ids, on_event, should_stop);
            callback.into_inner()?;
            Ok(outcomes.iter().map(py_outcome).collect())
        })
    }

    /// Look up the IDs of the apps that Workshop items require.
    #[allow(clippy::too_many_arguments)]
    fn app_dependencies(
        &self,
        py: Python<'_>,
        ids: Vec<u64>,
        max_in_flight: NonZeroUsize,
        timeout: Duration,
        poll_interval: Duration,
        on_result: Py<PyAny>,
        on_pause: Py<PyAny>,
    ) -> PyResult<()> {
        let options = QueryOptions {
            max_in_flight,
            timeout,
            poll_interval,
        };
        self.with(py, |client| {
            let mut callback = Ok(());
            let end = connected(client)?.app_dependencies(&ids, &options, |event| {
                callback = Python::attach(|py| match event {
                    QueryEvent::Finished(id, Ok(apps)) => {
                        on_result.call1(py, (id, apps, None::<String>)).map(drop)
                    }
                    QueryEvent::Finished(id, Err(error)) => {
                        let apps = Vec::<u32>::new();
                        on_result
                            .call1(py, (id, apps, Some(error.to_string())))
                            .map(drop)
                    }
                    QueryEvent::Paused(pause) => on_pause.call1(py, (pause,)).map(drop),
                });
                match callback {
                    Ok(()) => ControlFlow::Continue(()),
                    Err(_) => ControlFlow::Break(()),
                }
            });
            callback?;
            end.map_err(|e| SteamError::new_err(e.to_string()))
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

//! Bindings for `rimsort_steam` and `rimsort_core::subscriptions`.

use std::num::NonZeroUsize;
use std::ops::ControlFlow;
use std::sync::{Mutex, TryLockError};
use std::time::Duration;

use pyo3::create_exception;
use pyo3::exceptions::{PyRuntimeError, PyValueError};
use pyo3::prelude::*;
use rimsort_core::clock::SystemClock;
use rimsort_core::subscriptions::{self, Action, Event, Operation, Outcome};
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
            let client = connected(client)?;
            let outcomes = subscriptions::run(client, &SystemClock::new(), action, &ids, |event| {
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

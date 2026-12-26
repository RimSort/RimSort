//! The connection to the Steam client.

use std::fmt;
use std::sync::atomic::{AtomicBool, AtomicUsize, Ordering};
use std::sync::{Arc, Mutex, PoisonError};
use std::time::Duration;

use steamworks::{Client, PublishedFileId, SteamError};

use crate::app_dependencies::{self, QueryError};
use crate::clock::SystemClock;
use crate::subscriptions::{self, Action, Event, Failure, Operation, Outcome, Workshop};

/// Whether this process has a [`SteamClient`]. The Steamworks API is global to
/// the process, so shutting one client down would break any other.
static CONNECTED: AtomicBool = AtomicBool::new(false);

/// Why the Steamworks API could not be initialised.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum InitError {
    /// This process already has a [`SteamClient`].
    AlreadyConnected,
    /// Steam refused, for example because it is not running.
    Steam(String),
}

impl fmt::Display for InitError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::AlreadyConnected => write!(f, "this process is already connected to Steam"),
            Self::Steam(message) => f.write_str(message),
        }
    }
}

impl std::error::Error for InitError {}

/// Clears [`CONNECTED`] when dropped.
struct ConnectedGuard;

impl Drop for ConnectedGuard {
    fn drop(&mut self) {
        CONNECTED.store(false, Ordering::Release);
    }
}

/// A connection to the Steam client, shut down when dropped.
pub struct SteamClient {
    workshop: SteamWorkshop,
    // Declared last so that it drops after the client has shut down.
    _connected: ConnectedGuard,
}

impl SteamClient {
    /// Connect to the running Steam client.
    ///
    /// Steam reads the app ID from `steam_appid.txt` in the working directory.
    pub fn connect() -> Result<Self, InitError> {
        if CONNECTED.swap(true, Ordering::Acquire) {
            return Err(InitError::AlreadyConnected);
        }
        let connected = ConnectedGuard;
        let client = Client::init().map_err(|error| InitError::Steam(describe(&error)))?;
        Ok(Self {
            workshop: SteamWorkshop {
                client,
                finished: Arc::default(),
                unanswered: Arc::default(),
            },
            _connected: connected,
        })
    }

    /// Run `action` on every Workshop item in `ids`, reporting progress to
    /// `on_event`. See [`subscriptions::run`].
    pub fn run_subscriptions(
        &self,
        action: Action,
        ids: &[u64],
        on_event: impl FnMut(Event<'_>),
    ) -> Vec<Outcome> {
        subscriptions::run(&self.workshop, &SystemClock::new(), action, ids, on_event)
    }

    /// Return the IDs of the apps (such as DLC) that a Workshop item requires.
    ///
    /// Checks for the answer every `poll_interval` until `timeout`.
    pub fn app_dependencies(
        &self,
        id: u64,
        timeout: Duration,
        poll_interval: Duration,
    ) -> Result<Vec<u32>, QueryError> {
        // The query reads Steam's results itself, and would discard these.
        if self.workshop.unanswered.load(Ordering::Acquire) > 0 {
            return Err(QueryError::Busy);
        }
        app_dependencies::query_steam(
            &self.workshop.client,
            &SystemClock::new(),
            id,
            timeout,
            poll_interval,
        )
    }
}

/// Steam's own message for a failed initialisation, or the general reason if
/// it gave none.
fn describe(error: &steamworks::SteamAPIInitError) -> String {
    use steamworks::SteamAPIInitError::{FailedGeneric, NoSteamClient, VersionMismatch};
    match error {
        FailedGeneric(detail) | NoSteamClient(detail) | VersionMismatch(detail)
            if !detail.is_empty() =>
        {
            format!("{error}: {detail}")
        }
        _ => error.to_string(),
    }
}

/// The Steam Workshop as reached through a real client.
struct SteamWorkshop {
    client: Client,
    /// Results received but not yet returned by `poll`.
    finished: Arc<Mutex<Vec<Outcome>>>,
    /// Requests Steam has not answered, including ones we stopped waiting for.
    unanswered: Arc<AtomicUsize>,
}

impl SteamWorkshop {
    /// A handler that records the result of `operation` on `id`.
    fn record(
        &self,
        operation: Operation,
        id: u64,
    ) -> impl FnOnce(Result<(), SteamError>) + Send + 'static {
        let finished = Arc::clone(&self.finished);
        let unanswered = Arc::clone(&self.unanswered);
        unanswered.fetch_add(1, Ordering::AcqRel);
        move |result| {
            unanswered.fetch_sub(1, Ordering::AcqRel);
            finished
                .lock()
                .unwrap_or_else(PoisonError::into_inner)
                .push(Outcome {
                    operation,
                    id,
                    result: result.map_err(|error| Failure::Steam(error.to_string())),
                });
        }
    }
}

impl Workshop for SteamWorkshop {
    fn subscribe(&self, id: u64) {
        let handler = self.record(Operation::Subscribe, id);
        self.client
            .ugc()
            .subscribe_item(PublishedFileId(id), handler);
    }

    fn unsubscribe(&self, id: u64) {
        let handler = self.record(Operation::Unsubscribe, id);
        self.client
            .ugc()
            .unsubscribe_item(PublishedFileId(id), handler);
    }

    fn download(&self, id: u64) -> bool {
        self.client.ugc().download_item(PublishedFileId(id), true)
    }

    fn poll(&self) -> Vec<Outcome> {
        self.client.run_callbacks();
        std::mem::take(&mut *self.finished.lock().unwrap_or_else(PoisonError::into_inner))
    }
}

//! The connection to the Steam client.

use std::fmt;
use std::ops::ControlFlow;
use std::sync::atomic::{AtomicBool, AtomicUsize, Ordering};
use std::sync::{Arc, Mutex, PoisonError};

use rimsort_core::clock::SystemClock;
use rimsort_core::subscriptions::{Failure, Operation, Outcome, Workshop};
use steamworks::{Client, ItemState, PublishedFileId, SteamError};

use crate::app_dependencies::{self, QueryError, QueryEvent, QueryOptions};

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
    client: Client,
    /// Results received but not yet returned by `poll`.
    finished: Arc<Mutex<Vec<Outcome>>>,
    /// Requests Steam has not answered, including ones we stopped waiting for.
    unanswered: Arc<AtomicUsize>,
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
            client,
            finished: Arc::default(),
            unanswered: Arc::default(),
            _connected: connected,
        })
    }

    /// Look up the IDs of the apps (such as DLC) that Workshop items require.
    ///
    /// Passes the result for each of `ids` to `on_event` as it arrives, in any
    /// order, until that returns `Break`. Pauses if Steam refuses requests. Fails
    /// if it keeps refusing or stops answering, leaving items without a result.
    pub fn app_dependencies(
        &self,
        ids: &[u64],
        options: &QueryOptions,
        on_event: impl FnMut(QueryEvent) -> ControlFlow<()>,
    ) -> Result<(), QueryError> {
        // The query reads Steam's results itself, and would discard these.
        if self.unanswered.load(Ordering::Acquire) > 0 {
            return Err(QueryError::Busy);
        }
        app_dependencies::query_steam(&self.client, &SystemClock::new(), ids, options, on_event)
    }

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

impl Workshop for SteamClient {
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

    fn is_subscribed(&self, id: u64) -> bool {
        let state = self.client.ugc().item_state(PublishedFileId(id));
        state.contains(ItemState::SUBSCRIBED)
    }

    fn poll(&self) -> Vec<Outcome> {
        self.client.run_callbacks();
        std::mem::take(&mut *self.finished.lock().unwrap_or_else(PoisonError::into_inner))
    }
}

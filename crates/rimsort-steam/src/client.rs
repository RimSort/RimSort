//! The connection to the Steam client.

use std::fmt;
use std::ops::ControlFlow;
use std::sync::atomic::{AtomicBool, AtomicUsize, Ordering};
use std::sync::{Arc, Mutex, PoisonError};

use rimsort_core::clock::SystemClock;
use rimsort_core::subscriptions::{DownloadState, Failure, Operation, Outcome, Workshop};
use steamworks::{
    CallbackHandle, Client, DownloadItemResult, ItemState, PublishedFileId, SteamError,
};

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
    /// Keeps the results of downloads coming.
    _download_results: CallbackHandle,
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
        let finished = Arc::<Mutex<Vec<Outcome>>>::default();
        let app_id = client.utils().app_id();
        let downloaded = Arc::clone(&finished);
        let download_results = client.register_callback(move |result: DownloadItemResult| {
            // Steam reports the downloads of every app.
            if result.app_id == app_id {
                downloaded
                    .lock()
                    .unwrap_or_else(PoisonError::into_inner)
                    .push(Outcome {
                        operation: Operation::Download,
                        id: result.published_file_id.0,
                        result: result
                            .error
                            .map_or(Ok(()), |error| Err(Failure::Steam(error.to_string()))),
                    });
            }
        });
        Ok(Self {
            _download_results: download_results,
            client,
            finished,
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

    fn download_state(&self, id: u64) -> DownloadState {
        let ugc = self.client.ugc();
        let state = ugc.item_state(PublishedFileId(id));
        let unfinished =
            ItemState::NEEDS_UPDATE | ItemState::DOWNLOADING | ItemState::DOWNLOAD_PENDING;
        if state.contains(ItemState::INSTALLED) && !state.intersects(unfinished) {
            return DownloadState::Installed;
        }
        let (downloaded, total) = ugc
            .item_download_info(PublishedFileId(id))
            .unwrap_or_default();
        DownloadState::Unfinished { downloaded, total }
    }

    fn poll(&self) -> Vec<Outcome> {
        self.client.run_callbacks();
        std::mem::take(&mut *self.finished.lock().unwrap_or_else(PoisonError::into_inner))
    }
}

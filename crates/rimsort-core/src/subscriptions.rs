//! Subscribing to, unsubscribing from and re-downloading Workshop items.

use std::collections::{HashSet, VecDeque};
use std::fmt;
use std::io;
use std::path::PathBuf;
use std::time::Duration;

use crate::clock::Clock;
use crate::fs;

mod journal;
mod machine;
pub use journal::Journal;
use machine::{Batch, Effect, Input, Machine, Record, Resubscribe, Timer};

/// Gap between requests, and between checks for their results.
const REQUEST_INTERVAL: Duration = Duration::from_millis(100);
/// Pause after subscribing or unsubscribing, for Steam to act on it.
const STAGE_WAIT: Duration = Duration::from_secs(1);
/// Pause before unsubscribing. Steam fetches the list of subscribed items when a
/// client connects, and subscribes again to any that it had when it was asked.
const LIST_WAIT: Duration = Duration::from_secs(2);
/// How often to unsubscribe from items that Steam subscribed to again.
const UNSUBSCRIBE_ATTEMPTS: usize = 3;
/// How long to wait without a new result once every request is sent.
const RESULT_TIMEOUT: Duration = Duration::from_secs(30);
/// How long to wait for a download that does not progress. Steam reports no progress
/// while it checks the files of every installed item, which it does after a failed
/// download and takes minutes.
const DOWNLOAD_TIMEOUT: Duration = Duration::from_secs(15 * 60);
/// Gap between checks on the progress of a download.
const DOWNLOAD_CHECK_INTERVAL: Duration = Duration::from_secs(1);
/// How long an item must stay installed to count as downloaded without a result
/// from Steam. It can still look installed just after the download is requested.
const INSTALLED_WAIT: Duration = Duration::from_secs(3);

/// What to do with a set of Workshop items.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Action<'a> {
    /// Subscribe to each item.
    Subscribe,
    /// Unsubscribe from each item.
    Unsubscribe,
    /// Unsubscribe from each item, subscribe again and download it, one by one.
    Resubscribe {
        /// Which files of each item to delete, so that Steam downloads them. It
        /// only does so for files that are missing or outdated.
        cleanup: Option<&'a Cleanup>,
        /// Where to record the items that are being worked on.
        journal: Option<&'a Journal>,
    },
}

/// Which files of Workshop items to delete.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Cleanup {
    /// The folder that Steam installs the items of the app to.
    pub workshop_folder: PathBuf,
    /// Files with this extension stay.
    pub keep_extension: Option<String>,
}

impl Cleanup {
    fn folder(&self, id: u64) -> PathBuf {
        self.workshop_folder.join(id.to_string())
    }

    fn delete(&self, id: u64) -> io::Result<()> {
        fs::delete_files(&self.folder(id), self.keep_extension.as_deref())
    }
}

/// A single step for one item.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash)]
pub enum Operation {
    /// Subscribe to the item.
    Subscribe,
    /// Unsubscribe from the item.
    Unsubscribe,
    /// Delete the files of the item.
    Delete,
    /// Move the item to the front of the download queue.
    Download,
}

/// Why an operation did not succeed.
#[derive(Debug, Clone, PartialEq, Eq, Hash)]
pub enum Failure {
    /// Steam reported this error.
    Steam(String),
    /// The item was left alone, as the journal was not written for this reason.
    NotRecorded(String),
    /// Some files were not deleted, for this reason.
    NotDeleted(String),
    /// Steam did not queue the download.
    DownloadRefused,
    /// The download stopped progressing. Steam may still finish it.
    DownloadStalled,
    /// The caller asked to stop during the download. Steam may still finish it.
    DownloadLeft,
    /// The item was left alone, as an earlier one got stuck or the caller asked to
    /// stop.
    Skipped,
    /// Steam did not answer in time. It may still act on the request.
    TimedOut,
}

impl fmt::Display for Failure {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::Steam(message) => f.write_str(message),
            Self::NotRecorded(reason) => write!(f, "unable to record the progress: {reason}"),
            Self::NotDeleted(reason) => write!(f, "unable to delete files: {reason}"),
            Self::DownloadRefused => write!(f, "Steam did not queue the download"),
            Self::DownloadStalled => write!(f, "the download stopped progressing"),
            Self::DownloadLeft => write!(f, "stopped waiting for the download"),
            Self::Skipped => write!(f, "the item was not reached"),
            Self::TimedOut => write!(f, "Steam did not answer in time"),
        }
    }
}

impl std::error::Error for Failure {}

/// How an operation ended.
#[derive(Debug, Clone, PartialEq, Eq, Hash)]
pub struct Outcome {
    /// What was requested.
    pub operation: Operation,
    /// The Workshop item.
    pub id: u64,
    /// Whether it succeeded. A download succeeds once the item is installed.
    pub result: Result<(), Failure>,
}

/// Progress of [`run`].
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Event<'a> {
    /// An operation is about to be requested.
    Requested(Operation, u64),
    /// A download got further. `total` is 0 until Steam knows the size.
    Progressed {
        /// The Workshop item.
        id: u64,
        /// Bytes downloaded so far.
        downloaded: u64,
        /// Bytes to download.
        total: u64,
    },
    /// An operation ended.
    Finished(&'a Outcome),
}

/// How far Steam is with downloading an item.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash)]
pub enum DownloadState {
    /// The item is not installed or is out of date.
    Unfinished {
        /// Bytes downloaded so far.
        downloaded: u64,
        /// Bytes to download, or 0 if not known yet.
        total: u64,
    },
    /// The item is installed and up to date.
    Installed,
}

/// The Steam Workshop calls that [`run`] needs.
pub trait Workshop {
    /// Ask to subscribe to an item. The result arrives through `poll`.
    fn subscribe(&self, id: u64);
    /// Ask to unsubscribe from an item. The result arrives through `poll`.
    fn unsubscribe(&self, id: u64);
    /// Download an item before others, returning whether Steam accepted. If so,
    /// the result arrives through `poll` once the item is installed, though
    /// Steam may give none for an item that is already up to date.
    fn download(&self, id: u64) -> bool;
    /// Return whether Steam considers an item subscribed to.
    fn is_subscribed(&self, id: u64) -> bool;
    /// Return how far the download of an item is.
    fn download_state(&self, id: u64) -> DownloadState;
    /// Return the results that arrived since the last call.
    fn poll(&self) -> Vec<Outcome>;
}

/// Run `action` on every item in `ids`, reporting progress to `on_event`.
///
/// Returns one outcome per request, in the order they ended. Repeated IDs are
/// handled once, but unsubscribing is repeated if Steam subscribes again.
/// Downloads are waited for as long as they progress.
///
/// Resubscribing finishes each item before starting the next. The files
/// of an item are deleted once it is unsubscribed from. Any later, Steam may be
/// downloading the item already, as it can start to by itself once subscribed. Any
/// earlier, Steam may fail to download other items, as it reuses data from the files
/// of installed ones. An item that Steam does not unsubscribe from is left as it is.
/// If Steam stops answering or a download stalls, or once `should_stop` returns true,
/// so are the remaining ones.
///
/// An item is in the journal from before it is unsubscribed from, and stays there for
/// [`Journal::unfinished`] to check whether its files arrived.
///
/// Requesting several downloads at once would not be faster. Steam runs one Workshop
/// download per app at a time, and suspends it whenever another is requested.
pub fn run(
    workshop: &impl Workshop,
    clock: &impl Clock,
    action: Action<'_>,
    ids: &[u64],
    on_event: impl FnMut(Event<'_>),
    should_stop: impl FnMut() -> bool,
) -> Vec<Outcome> {
    let mut seen = HashSet::new();
    let ids: VecDeque<u64> = ids.iter().copied().filter(|id| seen.insert(*id)).collect();
    if ids.is_empty() {
        return Vec::new();
    }
    let (machine, effects) = match action {
        Action::Subscribe => Batch::subscribe(ids),
        Action::Unsubscribe => Batch::unsubscribe(ids),
        Action::Resubscribe { cleanup, .. } => Resubscribe::start(ids, cleanup.is_some()),
    };
    let (cleanup, journal) = match action {
        Action::Resubscribe { cleanup, journal } => (cleanup, journal),
        Action::Subscribe | Action::Unsubscribe => (None, None),
    };
    let driver = Driver {
        workshop,
        clock,
        cleanup,
        journal,
        on_event,
        timer: None,
        download: None,
        outcomes: Vec::new(),
    };
    driver.run(machine, effects.into(), should_stop)
}

/// Carries out what a [`Machine`] asks for, and tells it what happens.
struct Driver<'a, W, C, F> {
    workshop: &'a W,
    clock: &'a C,
    cleanup: Option<&'a Cleanup>,
    journal: Option<&'a Journal>,
    on_event: F,
    /// When the timer runs out.
    timer: Option<Duration>,
    /// The item being downloaded, and when to check on it.
    download: Option<(u64, Duration)>,
    outcomes: Vec<Outcome>,
}

impl<W: Workshop, C: Clock, F: FnMut(Event<'_>)> Driver<'_, W, C, F> {
    fn run(
        mut self,
        mut machine: Machine,
        mut effects: VecDeque<Effect>,
        mut should_stop: impl FnMut() -> bool,
    ) -> Vec<Outcome> {
        loop {
            while let Some(effect) = effects.pop_front() {
                if let Some(input) = self.carry_out(effect) {
                    effects.extend(machine.handle(input));
                }
            }
            if machine.is_done() {
                return self.outcomes;
            }
            for outcome in self.workshop.poll() {
                effects.extend(machine.handle(Input::Finished(outcome)));
            }
            if effects.is_empty() && should_stop() {
                effects.extend(machine.handle(Input::Stop));
            }
            if effects.is_empty()
                && let Some(input) = self.next_due()
            {
                effects.extend(machine.handle(input));
            } else if effects.is_empty() {
                self.clock.sleep(REQUEST_INTERVAL);
            }
        }
    }

    /// Carry out an effect, returning what it led to if that is known at once.
    fn carry_out(&mut self, effect: Effect) -> Option<Input> {
        match effect {
            Effect::Request(operation, id) => {
                (self.on_event)(Event::Requested(operation, id));
                let result = self.request(operation, id)?;
                Some(Input::Finished(Outcome {
                    operation,
                    id,
                    result,
                }))
            }
            Effect::Record(record, id) => self.record(record, id),
            Effect::CheckSubscribed(id) => {
                Some(Input::Subscribed(id, self.workshop.is_subscribed(id)))
            }
            Effect::SetTimer(timer) => {
                self.timer = Some(self.clock.now() + timer.duration());
                None
            }
            Effect::ReportProgress {
                id,
                downloaded,
                total,
            } => {
                (self.on_event)(Event::Progressed {
                    id,
                    downloaded,
                    total,
                });
                None
            }
            Effect::Report(outcome) => {
                if outcome.operation == Operation::Download {
                    self.download = None;
                }
                (self.on_event)(Event::Finished(&outcome));
                self.outcomes.push(outcome);
                None
            }
        }
    }

    fn record(&self, record: Record, id: u64) -> Option<Input> {
        let Some(journal) = self.journal else {
            return (record == Record::Begin).then_some(Input::Recorded(Ok(false)));
        };
        // Failing to write the others only means that the item is offered needlessly.
        let _ = match record {
            Record::Begin => {
                let result = journal.begin(id).map_err(|error| error.to_string());
                return Some(Input::Recorded(result));
            }
            Record::Complete => journal.subscribed(id),
            Record::Untouched => journal.forget(&[id]),
        };
        None
    }

    /// Start an operation, returning its result unless Steam gives it later.
    fn request(&mut self, operation: Operation, id: u64) -> Option<Result<(), Failure>> {
        match operation {
            Operation::Subscribe => self.workshop.subscribe(id),
            Operation::Unsubscribe => self.workshop.unsubscribe(id),
            Operation::Delete => {
                let result = self.cleanup.map_or(Ok(()), |cleanup| cleanup.delete(id));
                return Some(result.map_err(|error| Failure::NotDeleted(error.to_string())));
            }
            Operation::Download => {
                if !self.workshop.download(id) {
                    return Some(Err(Failure::DownloadRefused));
                }
                self.download = Some((id, self.clock.now() + DOWNLOAD_CHECK_INTERVAL));
            }
        }
        None
    }

    /// Return what has happened just because time has passed.
    fn next_due(&mut self) -> Option<Input> {
        let now = self.clock.now();
        // Goes before the timer, so that an item is still installed when it runs out.
        if let Some((id, check)) = &mut self.download
            && *check <= now
        {
            *check = now + DOWNLOAD_CHECK_INTERVAL;
            return Some(Input::Download(self.workshop.download_state(*id)));
        }
        let elapsed = self.timer.take_if(|end| *end <= now);
        elapsed.map(|_| Input::Elapsed)
    }
}

impl Timer {
    fn duration(self) -> Duration {
        match self {
            Self::List => LIST_WAIT,
            Self::Request => REQUEST_INTERVAL,
            Self::Answer => RESULT_TIMEOUT,
            Self::Stage => STAGE_WAIT,
            Self::Download => DOWNLOAD_TIMEOUT,
            Self::Installed => INSTALLED_WAIT,
        }
    }
}

#[cfg(test)]
mod tests {
    use std::cell::RefCell;

    use super::*;
    use crate::clock::ManualClock;

    /// Records calls and when they were made, and answers each request on the
    /// next poll unless told otherwise.
    struct FakeWorkshop<'a> {
        clock: &'a ManualClock,
        calls: RefCell<Vec<(Operation, u64, Duration)>>,
        answers: RefCell<Vec<Outcome>>,
        silent: Vec<(Operation, u64)>,
        failing: Vec<u64>,
        /// How often to unsubscribe from each item before Steam sticks to it.
        unsubscribes_needed: usize,
        /// The state of every download at a given time.
        download_state: fn(Duration) -> DownloadState,
    }

    fn unfinished(downloaded: u64) -> DownloadState {
        DownloadState::Unfinished {
            downloaded,
            total: 10,
        }
    }

    impl<'a> FakeWorkshop<'a> {
        fn new(clock: &'a ManualClock) -> Self {
            Self {
                clock,
                calls: RefCell::default(),
                answers: RefCell::default(),
                silent: Vec::new(),
                failing: Vec::new(),
                unsubscribes_needed: 1,
                download_state: |_| unfinished(0),
            }
        }

        fn call(&self, operation: Operation, id: u64) {
            self.calls
                .borrow_mut()
                .push((operation, id, self.clock.now()));
            let refused = operation == Operation::Download && self.failing.contains(&id);
            if !refused && !self.silent.contains(&(operation, id)) {
                self.answers.borrow_mut().push(Outcome {
                    operation,
                    id,
                    result: if self.failing.contains(&id) {
                        Err(Failure::Steam("no".into()))
                    } else {
                        Ok(())
                    },
                });
            }
        }

        fn order(&self) -> Vec<(Operation, u64)> {
            self.calls.borrow().iter().map(|c| (c.0, c.1)).collect()
        }
    }

    impl Workshop for FakeWorkshop<'_> {
        fn subscribe(&self, id: u64) {
            self.call(Operation::Subscribe, id);
        }
        fn unsubscribe(&self, id: u64) {
            self.call(Operation::Unsubscribe, id);
        }
        fn download(&self, id: u64) -> bool {
            self.call(Operation::Download, id);
            !self.failing.contains(&id)
        }
        fn is_subscribed(&self, id: u64) -> bool {
            let calls = self.order();
            let unsubscribes = calls.iter().filter(|c| **c == (Unsubscribe, id));
            unsubscribes.count() < self.unsubscribes_needed
        }
        fn download_state(&self, _id: u64) -> DownloadState {
            (self.download_state)(self.clock.now())
        }
        fn poll(&self) -> Vec<Outcome> {
            self.answers.take()
        }
    }

    use Operation::{Delete, Download, Subscribe, Unsubscribe};

    const RESUBSCRIBE: Action<'_> = Action::Resubscribe {
        cleanup: None,
        journal: None,
    };

    /// The errors of `outcomes`, all of which must have failed.
    fn failures(outcomes: &[Outcome]) -> Vec<(u64, &Failure)> {
        outcomes
            .iter()
            .map(|o| (o.id, o.result.as_ref().unwrap_err()))
            .collect()
    }

    fn run(
        workshop: &FakeWorkshop<'_>,
        clock: &ManualClock,
        action: Action<'_>,
        ids: &[u64],
        on_event: impl FnMut(Event<'_>),
    ) -> Vec<Outcome> {
        super::run(workshop, clock, action, ids, on_event, || false)
    }

    #[test]
    fn resubscribe_finishes_each_item_before_the_next() {
        let clock = ManualClock::default();
        let workshop = FakeWorkshop::new(&clock);
        let outcomes = run(&workshop, &clock, RESUBSCRIBE, &[1, 2], |_| {});
        assert_eq!(
            workshop.order(),
            [
                (Unsubscribe, 1),
                (Subscribe, 1),
                (Download, 1),
                (Unsubscribe, 2),
                (Subscribe, 2),
                (Download, 2),
            ]
        );
        assert_eq!(outcomes.len(), 6);
        assert!(outcomes.iter().all(|o| o.result.is_ok()));
        let calls = workshop.calls.borrow();
        assert_eq!(calls[0].2, LIST_WAIT);
        assert!(calls[1].2 - calls[0].2 >= STAGE_WAIT);
        assert!(calls[4].2 - calls[3].2 >= STAGE_WAIT);
    }

    #[test]
    fn returns_as_soon_as_everything_is_answered() {
        let clock = ManualClock::default();
        let workshop = FakeWorkshop::new(&clock);
        run(&workshop, &clock, Action::Subscribe, &[1, 2, 3], |_| {});
        assert_eq!(clock.now(), REQUEST_INTERVAL * 2);
    }

    #[test]
    fn unsubscribing_lets_steam_fetch_its_list_first() {
        let clock = ManualClock::default();
        let workshop = FakeWorkshop::new(&clock);
        run(&workshop, &clock, Action::Unsubscribe, &[1, 2], |_| {});
        assert_eq!(workshop.order(), [(Unsubscribe, 1), (Unsubscribe, 2)]);
        assert_eq!(workshop.calls.borrow()[0].2, LIST_WAIT);
    }

    #[test]
    fn unsubscribing_is_repeated_if_steam_subscribes_again() {
        let clock = ManualClock::default();
        let mut workshop = FakeWorkshop::new(&clock);
        workshop.unsubscribes_needed = 2;
        run(&workshop, &clock, Action::Unsubscribe, &[1], |_| {});
        assert_eq!(workshop.order(), [(Unsubscribe, 1); 2]);
        workshop.unsubscribes_needed = usize::MAX;
        workshop.calls.take();
        run(&workshop, &clock, Action::Unsubscribe, &[1], |_| {});
        assert_eq!(workshop.order(), [(Unsubscribe, 1); UNSUBSCRIBE_ATTEMPTS]);
    }

    #[test]
    fn failed_unsubscribes_are_not_repeated() {
        let clock = ManualClock::default();
        let mut workshop = FakeWorkshop::new(&clock);
        workshop.unsubscribes_needed = usize::MAX;
        workshop.failing = vec![1];
        workshop.silent = vec![(Unsubscribe, 2)];
        let outcomes = run(&workshop, &clock, Action::Unsubscribe, &[1, 2], |_| {});
        assert_eq!(workshop.order(), [(Unsubscribe, 1), (Unsubscribe, 2)]);
        assert_eq!(outcomes[1].result, Err(Failure::TimedOut));
        assert!(clock.now() < RESULT_TIMEOUT * 2);
    }

    #[test]
    fn unanswered_requests_time_out() {
        let clock = ManualClock::default();
        let mut workshop = FakeWorkshop::new(&clock);
        workshop.silent = vec![(Subscribe, 2)];
        let outcomes = run(&workshop, &clock, Action::Subscribe, &[1, 2], |_| {});
        assert_eq!(clock.now(), REQUEST_INTERVAL + RESULT_TIMEOUT);
        assert_eq!(outcomes[0].result, Ok(()));
        assert_eq!(
            (outcomes[1].id, &outcomes[1].result),
            (2, &Err(Failure::TimedOut))
        );
    }

    /// Resubscribe to an item whose download Steam gives no result for, and
    /// return the result of the download and how long it was waited for.
    fn download_without_result(
        download_state: fn(Duration) -> DownloadState,
    ) -> (Result<(), Failure>, Duration) {
        let clock = ManualClock::default();
        let mut workshop = FakeWorkshop::new(&clock);
        workshop.silent = vec![(Download, 1)];
        workshop.download_state = download_state;
        let outcomes = run(&workshop, &clock, RESUBSCRIBE, &[1], |_| {});
        let download = outcomes.iter().find(|o| o.operation == Download).unwrap();
        let requested = workshop.calls.borrow()[2].2;
        (download.result.clone(), clock.now() - requested)
    }

    #[test]
    fn progressing_downloads_are_waited_for() {
        let (result, waited) = download_without_result(|now| match now.as_secs() {
            seconds @ ..300 => unfinished(seconds / 30),
            _ => DownloadState::Installed,
        });
        assert_eq!(result, Ok(()));
        assert!(waited > Duration::from_secs(290));
    }

    #[test]
    fn download_progress_is_reported_when_it_changes() {
        let clock = ManualClock::default();
        let mut workshop = FakeWorkshop::new(&clock);
        workshop.silent = vec![(Download, 1)];
        workshop.download_state = |now| match now.as_secs() {
            ..10 => unfinished(0),
            10..20 => unfinished(7),
            _ => DownloadState::Installed,
        };
        let mut progress = Vec::new();
        run(&workshop, &clock, RESUBSCRIBE, &[1], |event| {
            if let Event::Progressed {
                id,
                downloaded,
                total,
            } = event
            {
                progress.push((id, downloaded, total));
            }
        });
        assert_eq!(progress, [(1, 0, 10), (1, 7, 10)]);
    }

    #[test]
    fn stalled_downloads_time_out() {
        let (result, waited) = download_without_result(|_| unfinished(5));
        assert_eq!(result, Err(Failure::DownloadStalled));
        assert_eq!(waited, DOWNLOAD_TIMEOUT);
    }

    #[test]
    fn each_download_waits_for_the_previous_one() {
        let clock = ManualClock::default();
        let mut workshop = FakeWorkshop::new(&clock);
        workshop.failing = vec![1];
        workshop.silent = vec![(Download, 2)];
        workshop.download_state = |now| match now.as_secs() {
            ..20 => unfinished(0),
            _ => DownloadState::Installed,
        };
        let mut ended = Vec::new();
        run(
            &workshop,
            &clock,
            RESUBSCRIBE,
            &[1, 2, 3],
            |event| match event {
                Event::Requested(Download, id) => ended.push((id, "requested")),
                Event::Finished(outcome) if outcome.operation == Download => {
                    ended.push((outcome.id, "finished"));
                }
                _ => {}
            },
        );
        let expected = [1, 2, 3].map(|id| [(id, "requested"), (id, "finished")]);
        assert_eq!(ended, expected.concat());
    }

    #[test]
    fn a_stalled_download_leaves_the_rest_alone() {
        let clock = ManualClock::default();
        let mut workshop = FakeWorkshop::new(&clock);
        workshop.silent = vec![(Download, 1)];
        let outcomes = run(&workshop, &clock, RESUBSCRIBE, &[1, 2, 3], |_| {});
        assert_eq!(workshop.order().last(), Some(&(Download, 1)));
        assert_eq!(
            failures(&outcomes[2..]),
            [
                (1, &Failure::DownloadStalled),
                (2, &Failure::Skipped),
                (3, &Failure::Skipped),
            ]
        );
    }

    #[test]
    fn stopping_leaves_the_rest_alone() {
        let clock = ManualClock::default();
        let workshop = FakeWorkshop::new(&clock);
        // While the first item is unsubscribed from, which must be completed.
        let should_stop = || clock.now() > LIST_WAIT;
        let outcomes = super::run(&workshop, &clock, RESUBSCRIBE, &[1, 2], |_| {}, should_stop);
        assert_eq!(
            workshop.order(),
            [(Unsubscribe, 1), (Subscribe, 1), (Download, 1)]
        );
        assert_eq!(outcomes.last().unwrap().result, Err(Failure::Skipped));
    }

    #[test]
    fn items_that_stay_subscribed_are_left_alone() {
        let clock = ManualClock::default();
        let mut workshop = FakeWorkshop::new(&clock);
        workshop.failing = vec![1];
        workshop.unsubscribes_needed = usize::MAX;
        let outcomes = run(&workshop, &clock, RESUBSCRIBE, &[1, 2], |_| {});
        assert_eq!(
            workshop.order(),
            [
                (Unsubscribe, 1),
                (Unsubscribe, 2),
                (Subscribe, 2),
                (Download, 2),
            ]
        );
        let download = outcomes.iter().find(|o| o.operation == Download).unwrap();
        assert_eq!(
            (download.id, &download.result),
            (1, &Err(Failure::Steam("no".into())))
        );
    }

    #[test]
    fn nothing_is_resubscribed_if_steam_does_not_answer() {
        let clock = ManualClock::default();
        let mut workshop = FakeWorkshop::new(&clock);
        workshop.silent = vec![(Unsubscribe, 1)];
        let ids = [1, 2];
        let outcomes = run(&workshop, &clock, RESUBSCRIBE, &ids, |_| {});
        assert_eq!(workshop.order(), [(Unsubscribe, 1), (Subscribe, 1)]);
        assert_eq!(
            failures(&outcomes[2..]),
            [(1, &Failure::TimedOut), (2, &Failure::Skipped)]
        );
    }

    #[test]
    fn files_are_deleted_between_unsubscribing_and_subscribing() {
        let folder = tempfile::tempdir().unwrap();
        for id in ["1", "2", "3"] {
            std::fs::create_dir(folder.path().join(id)).unwrap();
            for file in ["a.dds", "a.xml"] {
                std::fs::write(folder.path().join(id).join(file), "").unwrap();
            }
        }
        let files = |id: u64| {
            let entries = std::fs::read_dir(folder.path().join(id.to_string()));
            entries.map_or(0, Iterator::count)
        };
        for (keep_extension, left) in [(Some("dds".into()), 1), (None, 0)] {
            let clock = ManualClock::default();
            let workshop = FakeWorkshop::new(&clock);
            let cleanup = Cleanup {
                workshop_folder: folder.path().into(),
                keep_extension,
            };
            let action = Action::Resubscribe {
                cleanup: Some(&cleanup),
                journal: None,
            };
            let before = files(1);
            let mut seen = Vec::new();
            run(&workshop, &clock, action, &[1, 2], |event| {
                if let Event::Requested(operation, id) = event {
                    seen.push((operation, id, files(id)));
                }
            });
            let steps = [1, 2].map(|id| {
                [
                    (Unsubscribe, id, before),
                    (Delete, id, before),
                    (Subscribe, id, left),
                    (Download, id, left),
                ]
            });
            assert_eq!(seen, steps.concat());
        }
        assert_eq!(files(3), 2);
    }

    #[test]
    fn nothing_is_touched_unless_it_can_be_recorded() {
        let folder = tempfile::tempdir().unwrap();
        let journal = Journal::new(folder.path());
        let action = Action::Resubscribe {
            cleanup: None,
            journal: Some(&journal),
        };
        let clock = ManualClock::default();
        let workshop = FakeWorkshop::new(&clock);
        let outcomes = run(&workshop, &clock, action, &[1, 2], |_| {});
        assert_eq!(workshop.order(), []);
        assert!(matches!(
            failures(&outcomes)[..],
            [(1, Failure::NotRecorded(_)), (2, Failure::Skipped)]
        ));
    }

    #[test]
    fn items_that_steam_keeps_are_only_recorded_if_they_were() {
        let folder = tempfile::tempdir().unwrap();
        let cleanup = Cleanup {
            workshop_folder: folder.path().into(),
            keep_extension: None,
        };
        let journal = Journal::new(folder.path().join("journal"));
        journal.begin(2).unwrap();
        let action = Action::Resubscribe {
            cleanup: Some(&cleanup),
            journal: Some(&journal),
        };
        let clock = ManualClock::default();
        let mut workshop = FakeWorkshop::new(&clock);
        workshop.unsubscribes_needed = usize::MAX;
        workshop.failing = vec![1, 2];
        run(&workshop, &clock, action, &[1, 2], |_| {});
        assert_eq!(journal.unfinished(&cleanup).unwrap(), [2]);
    }

    #[test]
    fn items_are_downloaded_even_if_their_files_are_not_deleted() {
        let folder = tempfile::tempdir().unwrap();
        std::fs::write(folder.path().join("1"), "not a folder").unwrap();
        let cleanup = Cleanup {
            workshop_folder: folder.path().into(),
            keep_extension: None,
        };
        let action = Action::Resubscribe {
            cleanup: Some(&cleanup),
            journal: None,
        };
        let clock = ManualClock::default();
        let outcomes = run(&FakeWorkshop::new(&clock), &clock, action, &[1], |_| {});
        let failed: Vec<_> = outcomes.iter().filter(|o| o.result.is_err()).collect();
        assert!(matches!(
            failed[..],
            [Outcome {
                operation: Delete,
                id: 1,
                result: Err(Failure::NotDeleted(_))
            }]
        ));
        assert_eq!(outcomes.last().unwrap().operation, Download);
    }

    #[test]
    fn stopping_does_not_wait_for_the_current_download() {
        let clock = ManualClock::default();
        let mut workshop = FakeWorkshop::new(&clock);
        workshop.silent = vec![(Download, 1)];
        let should_stop = || clock.now() > Duration::from_secs(10);
        let ids = [1, 2];
        let outcomes = super::run(&workshop, &clock, RESUBSCRIBE, &ids, |_| {}, should_stop);
        assert_eq!(workshop.order().last(), Some(&(Download, 1)));
        assert_eq!(
            failures(&outcomes[2..]),
            [(1, &Failure::DownloadLeft), (2, &Failure::Skipped)]
        );
        assert!(clock.now() < Duration::from_secs(11));
    }

    #[test]
    fn briefly_looking_installed_does_not_finish_a_download() {
        let (result, waited) = download_without_result(|now| match now.as_secs() {
            ..7 | 20.. => DownloadState::Installed,
            _ => unfinished(0),
        });
        assert_eq!(result, Ok(()));
        assert!(waited > Duration::from_secs(18));
    }

    #[test]
    fn failures_are_reported_per_item() {
        let clock = ManualClock::default();
        let mut workshop = FakeWorkshop::new(&clock);
        workshop.failing = vec![2];
        let outcomes = run(&workshop, &clock, RESUBSCRIBE, &[1, 2], |_| {});
        let failed: Vec<_> = outcomes
            .iter()
            .filter_map(|o| o.result.as_ref().err().map(|e| (o.operation, o.id, e)))
            .collect();
        let refused = Failure::Steam("no".into());
        assert_eq!(
            failed,
            [
                (Unsubscribe, 2, &refused),
                (Subscribe, 2, &refused),
                (Download, 2, &Failure::DownloadRefused),
            ]
        );
    }

    #[test]
    fn events_cover_every_request_and_outcome() {
        let clock = ManualClock::default();
        let workshop = FakeWorkshop::new(&clock);
        let mut requested = Vec::new();
        let mut finished = Vec::new();
        let outcomes = run(&workshop, &clock, RESUBSCRIBE, &[7], |event| match event {
            Event::Requested(operation, id) => requested.push((operation, id)),
            Event::Finished(outcome) => finished.push(outcome.clone()),
            Event::Progressed { .. } => {}
        });
        assert_eq!(requested, workshop.order());
        assert_eq!(finished, outcomes);
    }

    #[test]
    fn repeated_ids_are_handled_once() {
        let clock = ManualClock::default();
        let workshop = FakeWorkshop::new(&clock);
        run(&workshop, &clock, Action::Subscribe, &[1, 2, 1], |_| {});
        assert_eq!(workshop.order(), [(Subscribe, 1), (Subscribe, 2)]);
    }

    #[test]
    fn results_of_earlier_runs_are_ignored() {
        let clock = ManualClock::default();
        let workshop = FakeWorkshop::new(&clock);
        workshop.answers.borrow_mut().push(Outcome {
            operation: Subscribe,
            id: 99,
            result: Ok(()),
        });
        let outcomes = run(&workshop, &clock, Action::Subscribe, &[1], |_| {});
        assert_eq!(outcomes.iter().map(|o| o.id).collect::<Vec<_>>(), [1]);
    }

    #[test]
    fn nothing_to_do_returns_at_once() {
        let clock = ManualClock::default();
        let workshop = FakeWorkshop::new(&clock);
        for action in [Action::Subscribe, Action::Unsubscribe, RESUBSCRIBE] {
            assert!(run(&workshop, &clock, action, &[], |_| {}).is_empty());
        }
        assert_eq!(clock.now(), Duration::ZERO);
    }
}

/// Property tests of resubscribing, against a Steam that answers late or never,
/// refuses, or reports downloads oddly.
#[cfg(test)]
mod properties {
    use std::cell::RefCell;
    use std::collections::BTreeMap;

    use proptest::prelude::*;

    use super::Operation::{Delete, Download, Subscribe, Unsubscribe};
    use super::*;
    use crate::clock::ManualClock;

    /// How Steam handles a request to subscribe or unsubscribe.
    #[derive(Debug, Clone)]
    struct Reply {
        delay: Duration,
        accepted: bool,
        /// Steam can act on a request without ever answering it.
        answered: bool,
    }

    /// How Steam handles one item.
    #[derive(Debug, Clone)]
    struct Behaviour {
        subscribed: bool,
        unsubscribe: Reply,
        subscribe: Reply,
        download_accepted: bool,
        /// States of the download, and how long each lasts. The last one stays.
        download: Vec<(DownloadState, Duration)>,
        /// When Steam answers the download, and whether it succeeded.
        download_answer: Option<(Duration, bool)>,
    }

    struct Item {
        behaviour: Behaviour,
        /// When the subscription changed, in order, and to what.
        changes: Vec<(Duration, bool)>,
        download_requested: Option<Duration>,
    }

    struct SimulatedSteam<'a> {
        clock: &'a ManualClock,
        items: RefCell<BTreeMap<u64, Item>>,
        answers: RefCell<Vec<(Duration, Outcome)>>,
    }

    impl SimulatedSteam<'_> {
        fn change(&self, operation: Operation, id: u64) {
            let mut items = self.items.borrow_mut();
            let item = items.get_mut(&id).unwrap();
            let reply = match operation {
                Subscribe => &item.behaviour.subscribe,
                _ => &item.behaviour.unsubscribe,
            };
            // Steam handles the requests for an item in order.
            let earliest = item.changes.last().map_or(Duration::ZERO, |c| c.0);
            let at = earliest.max(self.clock.now() + reply.delay);
            if reply.answered {
                self.answer(at, operation, id, reply.accepted);
            }
            if reply.accepted {
                item.changes.push((at, operation == Subscribe));
            }
        }

        fn answer(&self, at: Duration, operation: Operation, id: u64, succeeded: bool) {
            let result = if succeeded {
                Ok(())
            } else {
                Err(Failure::Steam("no".into()))
            };
            self.answers.borrow_mut().push((
                at,
                Outcome {
                    operation,
                    id,
                    result,
                },
            ));
        }

        fn subscribed_at(&self, id: u64, time: Duration) -> bool {
            let item = &self.items.borrow()[&id];
            let change = item.changes.iter().rfind(|c| c.0 <= time);
            change.map_or(item.behaviour.subscribed, |c| c.1)
        }
    }

    impl Workshop for SimulatedSteam<'_> {
        fn subscribe(&self, id: u64) {
            self.change(Subscribe, id);
        }
        fn unsubscribe(&self, id: u64) {
            self.change(Unsubscribe, id);
        }
        fn download(&self, id: u64) -> bool {
            let now = self.clock.now();
            let mut items = self.items.borrow_mut();
            let item = items.get_mut(&id).unwrap();
            item.download_requested = Some(now);
            if let Some((delay, succeeded)) = item.behaviour.download_answer
                && item.behaviour.download_accepted
            {
                self.answer(now + delay, Download, id, succeeded);
            }
            item.behaviour.download_accepted
        }
        fn is_subscribed(&self, id: u64) -> bool {
            self.subscribed_at(id, self.clock.now())
        }
        fn download_state(&self, id: u64) -> DownloadState {
            let item = &self.items.borrow()[&id];
            let mut left = self.clock.now() - item.download_requested.unwrap();
            let states = &item.behaviour.download;
            for &(state, duration) in states {
                if left < duration {
                    return state;
                }
                left -= duration;
            }
            states.last().unwrap().0
        }
        fn poll(&self) -> Vec<Outcome> {
            let now = self.clock.now();
            let mut answers = self.answers.borrow_mut();
            answers
                .extract_if(.., |a| a.0 <= now)
                .map(|a| a.1)
                .collect()
        }
    }

    /// Mostly quick, but at times longer than what is waited for.
    fn delay(limit: Duration) -> impl Strategy<Value = Duration> {
        let limit = u64::try_from(limit.as_millis()).unwrap();
        prop_oneof![4 => 0..2000u64, 1 => 0..limit * 3 / 2].prop_map(Duration::from_millis)
    }

    fn reply() -> impl Strategy<Value = Reply> {
        (
            delay(RESULT_TIMEOUT),
            proptest::bool::weighted(0.8),
            proptest::bool::weighted(0.8),
        )
            .prop_map(|(delay, accepted, answered)| Reply {
                delay,
                accepted,
                answered,
            })
    }

    fn download_state() -> impl Strategy<Value = DownloadState> {
        prop_oneof![
            Just(DownloadState::Installed),
            (0..4u64, 0..4u64)
                .prop_map(|(downloaded, total)| DownloadState::Unfinished { downloaded, total }),
        ]
    }

    fn behaviour() -> impl Strategy<Value = Behaviour> {
        (
            proptest::bool::weighted(0.8),
            reply(),
            reply(),
            proptest::bool::weighted(0.9),
            proptest::collection::vec((download_state(), delay(DOWNLOAD_TIMEOUT)), 1..5),
            proptest::option::of((delay(DOWNLOAD_TIMEOUT), any::<bool>())),
        )
            .prop_map(
                |(
                    subscribed,
                    unsubscribe,
                    subscribe,
                    download_accepted,
                    download,
                    download_answer,
                )| {
                    Behaviour {
                        subscribed,
                        unsubscribe,
                        subscribe,
                        download_accepted,
                        download,
                        download_answer,
                    }
                },
            )
    }

    /// An event, and whether its item was subscribed to at the time.
    #[derive(Debug, Clone, PartialEq)]
    enum Seen {
        Requested(Operation, u64, bool),
        Finished(Operation, u64),
    }

    proptest! {
        #![proptest_config(ProptestConfig { failure_persistence: None, ..ProptestConfig::with_cases(2000) })]

        #[test]
        fn resubscribing_is_safe_whatever_steam_does(
            behaviours in proptest::collection::vec(behaviour(), 1..5),
            stop_at in proptest::option::of(delay(Duration::from_secs(60))),
        ) {
            let clock = ManualClock::default();
            let ids: Vec<u64> = (0..).take(behaviours.len()).collect();
            let items = ids.iter().copied().zip(behaviours.iter().cloned().map(|behaviour| Item {
                behaviour,
                changes: Vec::new(),
                download_requested: None,
            }));
            let steam = SimulatedSteam {
                clock: &clock,
                items: RefCell::new(items.collect()),
                answers: RefCell::default(),
            };
            // Only the order matters here, so there are no files.
            let cleanup = Cleanup {
                workshop_folder: "missing".into(),
                keep_extension: None,
            };
            let mut seen = Vec::new();
            let outcomes = run(
                &steam,
                &clock,
                Action::Resubscribe {
                    cleanup: Some(&cleanup),
                    journal: None,
                },
                &ids,
                |event| match event {
                    Event::Requested(operation, id) => {
                        seen.push(Seen::Requested(operation, id, steam.is_subscribed(id)));
                    }
                    Event::Finished(outcome) => {
                        seen.push(Seen::Finished(outcome.operation, outcome.id));
                    }
                    Event::Progressed { .. } => {}
                },
                || stop_at.is_some_and(|at| clock.now() >= at),
            );

            // Every item gets one result, in order, so one is done before the next.
            let downloads: Vec<_> = outcomes.iter().filter(|o| o.operation == Download).collect();
            prop_assert_eq!(downloads.iter().map(|o| o.id).collect::<Vec<_>>(), ids.clone());
            let order: Vec<u64> = seen
                .iter()
                .map(|s| match *s { Seen::Requested(_, id, _) | Seen::Finished(_, id) => id })
                .collect();
            prop_assert!(order.is_sorted(), "items overlap: {:?}", seen);

            // Once stuck or told to stop, the remaining items are left alone.
            if let Some(stuck) = downloads.iter().find(|o| matches!(
                o.result,
                Err(Failure::TimedOut | Failure::DownloadStalled | Failure::DownloadLeft | Failure::Skipped)
            )) {
                let later = |s: &&Seen| matches!(s, Seen::Requested(_, id, _) if *id > stuck.id);
                prop_assert_eq!(seen.iter().find(later), None);
            }

            // It ends, however often the downloads get further.
            let states: usize = behaviours.iter().map(|b| b.download.len() + 1).sum();
            let limit = LIST_WAIT
                + (RESULT_TIMEOUT * 2 + STAGE_WAIT + Duration::from_secs(2)) * u32::try_from(ids.len()).unwrap()
                + (DOWNLOAD_TIMEOUT + Duration::from_secs(2)) * u32::try_from(states).unwrap();
            prop_assert!(clock.now() <= limit);

            let end = Duration::MAX;
            for (&id, behaviour) in ids.iter().zip(&behaviours) {
                let requested = |operation| seen.iter().find_map(|s| match *s {
                    Seen::Requested(o, i, subscribed) if (o, i) == (operation, id) => Some(subscribed),
                    _ => None,
                });
                // Files are only deleted while Steam does not use them.
                prop_assert_ne!(requested(Delete), Some(true), "files of {} deleted too early", id);
                // Deleted files are always downloaded again.
                prop_assert_eq!(requested(Delete).is_some(), requested(Download).is_some());
                let position = |operation| seen.iter().position(|s| {
                    matches!(s, Seen::Requested(o, i, _) if (*o, *i) == (operation, id))
                });
                if let Some(deleted) = position(Delete) {
                    prop_assert!(position(Unsubscribe) < Some(deleted));
                    prop_assert!(Some(deleted) < position(Subscribe));
                    prop_assert!(position(Subscribe) < position(Download));
                }
                // Steam may act on a request after it was given up on.
                if behaviour.subscribed && behaviour.subscribe.accepted {
                    prop_assert!(steam.subscribed_at(id, end), "{} is left unsubscribed", id);
                }
                if requested(Unsubscribe).is_none() {
                    prop_assert!(steam.items.borrow()[&id].changes.is_empty());
                }
                // Success means that Steam said so, or that the item is installed.
                if downloads[usize::try_from(id).unwrap()].result.is_ok() {
                    let installs = behaviour.download.iter().any(|d| d.0 == DownloadState::Installed);
                    prop_assert!(installs || behaviour.download_answer.is_some_and(|a| a.1));
                }
            }
        }
    }
}

/// Property tests of repairing items after interruptions, such as Steam quitting.
#[cfg(test)]
mod recovery {
    use std::cell::{Cell, RefCell};
    use std::collections::BTreeMap;
    use std::panic::{AssertUnwindSafe, catch_unwind, resume_unwind};

    use proptest::prelude::*;

    use super::Operation::{Download, Subscribe, Unsubscribe};
    use super::*;
    use crate::clock::ManualClock;

    /// When everything stops.
    #[derive(Debug, Clone, Copy)]
    enum Cut {
        After(Duration),
        AtEvent(usize),
    }

    /// Unwinds out of a run that is cut off.
    struct CutOff;

    /// What Steam knows about an item.
    struct Item {
        subscribed: bool,
        /// Steam does not download such items, even if they have no files.
        believed_installed: bool,
    }

    /// Remembers items between runs, and has their files in a real folder.
    struct RestartingSteam<'a> {
        clock: &'a ManualClock,
        cleanup: &'a Cleanup,
        items: RefCell<BTreeMap<u64, Item>>,
        /// Requests that are not done yet, and when they will be.
        requests: RefCell<Vec<(Duration, Operation, u64)>>,
        reply_time: Duration,
        download_time: Duration,
        cut_time: Cell<Option<Duration>>,
        events_left: Cell<Option<usize>>,
    }

    impl RestartingSteam<'_> {
        fn install(&self, id: u64) {
            std::fs::create_dir_all(self.cleanup.folder(id)).unwrap();
            for file in ["About.xml", "a.dds"] {
                std::fs::write(self.cleanup.folder(id).join(file), "").unwrap();
            }
        }

        fn request(&self, operation: Operation, id: u64, time: Duration) {
            self.cut_if_due();
            let done = self.clock.now() + time;
            self.requests.borrow_mut().push((done, operation, id));
        }

        fn complete(&self, operation: Operation, id: u64) {
            let mut items = self.items.borrow_mut();
            let item = items.get_mut(&id).unwrap();
            match operation {
                Subscribe => item.subscribed = true,
                Unsubscribe => {
                    item.subscribed = false;
                    item.believed_installed = false;
                }
                _ => {
                    self.install(id);
                    item.believed_installed = true;
                }
            }
        }

        fn cut_if_due(&self) {
            if self.cut_time.get().is_some_and(|t| self.clock.now() >= t) {
                resume_unwind(Box::new(CutOff));
            }
        }

        fn count_event(&self) {
            if let Some(left) = self.events_left.get() {
                if left == 0 {
                    resume_unwind(Box::new(CutOff));
                }
                self.events_left.set(Some(left - 1));
            }
        }

        /// Resubscribe to `ids`, unless that is cut off.
        fn run(&self, ids: &[u64], journal: &Journal, cut: Option<Cut>) -> Option<Vec<Outcome>> {
            let (time, events) = match cut {
                Some(Cut::After(time)) => (Some(self.clock.now() + time), None),
                Some(Cut::AtEvent(count)) => (None, Some(count)),
                None => (None, None),
            };
            self.cut_time.set(time);
            self.events_left.set(events);
            let action = Action::Resubscribe {
                cleanup: Some(self.cleanup),
                journal: Some(journal),
            };
            let on_event = |_: Event<'_>| self.count_event();
            let result = catch_unwind(AssertUnwindSafe(|| {
                run(self, self.clock, action, ids, on_event, || false)
            }));
            match result {
                Ok(outcomes) => Some(outcomes),
                Err(cause) if cause.is::<CutOff>() => None,
                Err(cause) => resume_unwind(cause),
            }
        }

        /// Start again, having completed the open requests or lost them.
        fn restart(&self, completed: bool) {
            for (_, operation, id) in self.requests.take() {
                if completed {
                    self.complete(operation, id);
                }
            }
            for (&id, item) in self.items.borrow_mut().iter_mut() {
                item.believed_installed = item.subscribed;
                if !item.subscribed {
                    fs::delete_files(&self.cleanup.folder(id), None).unwrap();
                }
            }
        }

        /// The items without a subscription or files.
        fn broken(&self) -> Vec<u64> {
            let items = self.items.borrow();
            let broken = items.iter().filter(|(id, item)| {
                !item.subscribed || !self.cleanup.folder(**id).join("About.xml").exists()
            });
            broken.map(|(id, _)| *id).collect()
        }
    }

    impl Workshop for RestartingSteam<'_> {
        fn subscribe(&self, id: u64) {
            self.request(Subscribe, id, self.reply_time);
        }
        fn unsubscribe(&self, id: u64) {
            self.request(Unsubscribe, id, self.reply_time);
        }
        fn download(&self, id: u64) -> bool {
            if !self.items.borrow()[&id].believed_installed {
                self.request(Download, id, self.download_time);
            }
            true
        }
        fn is_subscribed(&self, id: u64) -> bool {
            self.items.borrow()[&id].subscribed
        }
        fn download_state(&self, id: u64) -> DownloadState {
            if self.items.borrow()[&id].believed_installed {
                return DownloadState::Installed;
            }
            DownloadState::Unfinished {
                downloaded: 0,
                total: 0,
            }
        }
        fn poll(&self) -> Vec<Outcome> {
            self.cut_if_due();
            let now = self.clock.now();
            let mut requests = self.requests.borrow_mut();
            let done = requests.extract_if(.., |request| request.0 <= now);
            done.map(|(_, operation, id)| {
                self.complete(operation, id);
                Outcome {
                    operation,
                    id,
                    result: Ok(()),
                }
            })
            .collect()
        }
    }

    fn milliseconds(range: std::ops::Range<u64>) -> impl Strategy<Value = Duration> {
        range.prop_map(Duration::from_millis)
    }

    /// Mostly early enough to interrupt something.
    fn cut() -> impl Strategy<Value = Cut> {
        prop_oneof![
            milliseconds(0..60_000).prop_map(Cut::After),
            (0..24usize).prop_map(Cut::AtEvent),
        ]
    }

    proptest! {
        #![proptest_config(ProptestConfig { failure_persistence: None, ..ProptestConfig::with_cases(150) })]

        #[test]
        fn interrupted_items_are_repaired(
            count in 1..4u64,
            reply_time in milliseconds(0..3000),
            download_time in milliseconds(0..20_000),
            interruptions in proptest::collection::vec((cut(), any::<bool>()), 1..4),
        ) {
            let folder = tempfile::tempdir().unwrap();
            let cleanup = Cleanup {
                workshop_folder: folder.path().into(),
                keep_extension: Some("dds".into()),
            };
            let journal = Journal::new(folder.path().join("journal"));
            let clock = ManualClock::default();
            let installed = || Item { subscribed: true, believed_installed: true };
            let steam = RestartingSteam {
                clock: &clock,
                cleanup: &cleanup,
                items: RefCell::new((0..count).map(|id| (id, installed())).collect()),
                requests: RefCell::default(),
                reply_time,
                download_time,
                cut_time: Cell::default(),
                events_left: Cell::default(),
            };
            let mut ids: Vec<u64> = (0..count).collect();
            for &id in &ids {
                steam.install(id);
            }

            // The first run is for all items, and the others for what is left.
            for (cut, completed) in interruptions {
                steam.run(&ids, &journal, Some(cut));
                steam.restart(completed);
                ids = journal.unfinished(&cleanup).unwrap();
                let broken = steam.broken();
                prop_assert!(broken.iter().all(|id| ids.contains(id)), "{broken:?} not in {ids:?}");
            }

            let outcomes = steam.run(&ids, &journal, None).unwrap();
            prop_assert!(outcomes.iter().all(|o| o.result.is_ok()), "{outcomes:?}");
            prop_assert!(steam.broken().is_empty());
            prop_assert!(journal.unfinished(&cleanup).unwrap().is_empty());
        }
    }
}

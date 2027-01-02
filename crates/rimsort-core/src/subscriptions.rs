//! Subscribing to, unsubscribing from and re-downloading Workshop items.

use std::collections::HashSet;
use std::fmt;
use std::time::Duration;

use crate::clock::Clock;

/// Gap between requests, and between checks for their results.
const REQUEST_INTERVAL: Duration = Duration::from_millis(100);
/// Pause between the stages of a resubscribe, for Steam to act on each one.
const STAGE_WAIT: Duration = Duration::from_secs(1);
/// Pause before unsubscribing. Steam fetches the list of subscribed items when a
/// client connects, and subscribes again to any that it had when it was asked.
const LIST_WAIT: Duration = Duration::from_secs(2);
/// How often to unsubscribe from items that Steam subscribed to again.
const UNSUBSCRIBE_ATTEMPTS: usize = 3;
/// How long to wait for results once every request is sent.
const RESULT_TIMEOUT: Duration = Duration::from_secs(30);

/// What to do with a set of Workshop items.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Action {
    /// Subscribe to each item.
    Subscribe,
    /// Unsubscribe from each item.
    Unsubscribe,
    /// Unsubscribe, subscribe again and download, so Steam fetches the files
    /// afresh.
    Resubscribe,
}

/// A single request to Steam about one item.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash)]
pub enum Operation {
    /// Subscribe to the item.
    Subscribe,
    /// Unsubscribe from the item.
    Unsubscribe,
    /// Move the item to the front of the download queue.
    Download,
}

/// Why an operation did not succeed.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum Failure {
    /// Steam reported this error.
    Steam(String),
    /// Steam did not queue the download.
    DownloadRefused,
    /// Steam did not answer in time. It may still act on the request.
    TimedOut,
}

impl fmt::Display for Failure {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::Steam(message) => f.write_str(message),
            Self::DownloadRefused => write!(f, "Steam did not queue the download"),
            Self::TimedOut => write!(f, "Steam did not answer in time"),
        }
    }
}

impl std::error::Error for Failure {}

/// How an operation ended.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Outcome {
    /// What was requested.
    pub operation: Operation,
    /// The Workshop item.
    pub id: u64,
    /// Whether it succeeded. For a download, whether Steam queued it.
    pub result: Result<(), Failure>,
}

/// Progress of [`run`].
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Event<'a> {
    /// An operation is about to be requested.
    Requested(Operation, u64),
    /// An operation ended.
    Finished(&'a Outcome),
}

/// The Steam Workshop calls that [`run`] needs.
pub trait Workshop {
    /// Ask to subscribe to an item. The result arrives through `poll`.
    fn subscribe(&self, id: u64);
    /// Ask to unsubscribe from an item. The result arrives through `poll`.
    fn unsubscribe(&self, id: u64);
    /// Download an item before others, returning whether Steam accepted.
    fn download(&self, id: u64) -> bool;
    /// Return whether Steam considers an item subscribed to.
    fn is_subscribed(&self, id: u64) -> bool;
    /// Return the results that arrived since the last call.
    fn poll(&self) -> Vec<Outcome>;
}

/// Run `action` on every item in `ids`, reporting progress to `on_event`.
///
/// Returns one outcome per request, in the order they ended. Repeated IDs are
/// handled once, but unsubscribing is repeated if Steam subscribes again.
///
/// A resubscribe finishes each stage for all items before starting the next:
/// mixing them lets Steam subscribe before it has unsubscribed, which leaves
/// items subscribed but not downloaded.
pub fn run(
    workshop: &impl Workshop,
    clock: &impl Clock,
    action: Action,
    ids: &[u64],
    on_event: impl FnMut(Event<'_>),
) -> Vec<Outcome> {
    let mut seen = HashSet::new();
    let ids: Vec<u64> = ids.iter().copied().filter(|id| seen.insert(*id)).collect();
    let mut run = Run {
        workshop,
        clock,
        on_event,
        pending: Vec::new(),
        outcomes: Vec::new(),
    };
    match action {
        Action::Subscribe => {
            run.request_all(Operation::Subscribe, &ids);
            run.wait_for_results();
        }
        Action::Unsubscribe | Action::Resubscribe if ids.is_empty() => {}
        Action::Unsubscribe => run.unsubscribe_all(ids),
        Action::Resubscribe => {
            run.request_all(Operation::Unsubscribe, &ids);
            run.wait(STAGE_WAIT);
            run.request_all(Operation::Subscribe, &ids);
            run.wait(STAGE_WAIT);
            run.request_all(Operation::Download, &ids);
            run.wait_for_results();
        }
    }
    run.finish()
}

struct Run<'a, W, C, F> {
    workshop: &'a W,
    clock: &'a C,
    on_event: F,
    /// Requests with no result yet, oldest first.
    pending: Vec<(Operation, u64)>,
    outcomes: Vec<Outcome>,
}

impl<W: Workshop, C: Clock, F: FnMut(Event<'_>)> Run<'_, W, C, F> {
    fn request_all(&mut self, operation: Operation, ids: &[u64]) {
        for (index, &id) in ids.iter().enumerate() {
            if index > 0 {
                self.clock.sleep(REQUEST_INTERVAL);
            }
            (self.on_event)(Event::Requested(operation, id));
            match operation {
                Operation::Subscribe => {
                    self.pending.push((operation, id));
                    self.workshop.subscribe(id);
                }
                Operation::Unsubscribe => {
                    self.pending.push((operation, id));
                    self.workshop.unsubscribe(id);
                }
                Operation::Download => {
                    let accepted = self.workshop.download(id);
                    self.end(Outcome {
                        operation,
                        id,
                        result: accepted.then_some(()).ok_or(Failure::DownloadRefused),
                    });
                }
            }
            self.collect();
        }
    }

    fn unsubscribe_all(&mut self, mut ids: Vec<u64>) {
        self.wait(LIST_WAIT);
        for _ in 0..UNSUBSCRIBE_ATTEMPTS {
            self.request_all(Operation::Unsubscribe, &ids);
            self.wait_for_results();
            self.wait(STAGE_WAIT);
            // Repeating a request that failed or got no answer is no use.
            ids.retain(|&id| {
                self.workshop.is_subscribed(id)
                    && self
                        .outcomes
                        .iter()
                        .rfind(|o| o.id == id)
                        .is_some_and(|o| o.result.is_ok())
            });
            if ids.is_empty() {
                break;
            }
        }
    }

    /// Wait for the whole of `duration`, collecting results meanwhile.
    fn wait(&mut self, duration: Duration) {
        let end = self.clock.now() + duration;
        while self.clock.now() < end {
            self.clock.sleep(REQUEST_INTERVAL);
            self.collect();
        }
    }

    fn collect(&mut self) {
        for outcome in self.workshop.poll() {
            let request = (outcome.operation, outcome.id);
            // Anything else answers a request from an earlier run.
            if let Some(index) = self.pending.iter().position(|p| *p == request) {
                self.pending.remove(index);
                self.end(outcome);
            }
        }
    }

    fn end(&mut self, outcome: Outcome) {
        (self.on_event)(Event::Finished(&outcome));
        self.outcomes.push(outcome);
    }

    /// Wait for the remaining results, up to the timeout.
    fn wait_for_results(&mut self) {
        let end = self.clock.now() + RESULT_TIMEOUT;
        self.collect();
        while !self.pending.is_empty() && self.clock.now() < end {
            self.clock.sleep(REQUEST_INTERVAL);
            self.collect();
        }
    }

    /// Give up on the results that did not come.
    fn finish(mut self) -> Vec<Outcome> {
        for (operation, id) in std::mem::take(&mut self.pending) {
            self.end(Outcome {
                operation,
                id,
                result: Err(Failure::TimedOut),
            });
        }
        self.outcomes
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
        silent: Vec<u64>,
        failing: Vec<u64>,
        /// How often to unsubscribe from each item before Steam sticks to it.
        unsubscribes_needed: usize,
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
            }
        }

        fn call(&self, operation: Operation, id: u64) {
            self.calls
                .borrow_mut()
                .push((operation, id, self.clock.now()));
            if operation != Operation::Download && !self.silent.contains(&id) {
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
        fn poll(&self) -> Vec<Outcome> {
            self.answers.take()
        }
    }

    use Operation::{Download, Subscribe, Unsubscribe};

    #[test]
    fn resubscribe_finishes_each_stage_before_the_next() {
        let clock = ManualClock::default();
        let workshop = FakeWorkshop::new(&clock);
        let outcomes = run(&workshop, &clock, Action::Resubscribe, &[1, 2], |_| {});
        assert_eq!(
            workshop.order(),
            [
                (Unsubscribe, 1),
                (Unsubscribe, 2),
                (Subscribe, 1),
                (Subscribe, 2),
                (Download, 1),
                (Download, 2),
            ]
        );
        assert_eq!(outcomes.len(), 6);
        assert!(outcomes.iter().all(|o| o.result.is_ok()));
        let calls = workshop.calls.borrow();
        assert_eq!(calls[1].2 - calls[0].2, REQUEST_INTERVAL);
        assert!(calls[2].2 - calls[1].2 >= STAGE_WAIT);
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
        workshop.silent = vec![2];
        let outcomes = run(&workshop, &clock, Action::Unsubscribe, &[1, 2], |_| {});
        assert_eq!(workshop.order(), [(Unsubscribe, 1), (Unsubscribe, 2)]);
        assert_eq!(outcomes[1].result, Err(Failure::TimedOut));
        assert!(clock.now() < RESULT_TIMEOUT * 2);
    }

    #[test]
    fn unanswered_requests_time_out() {
        let clock = ManualClock::default();
        let mut workshop = FakeWorkshop::new(&clock);
        workshop.silent = vec![2];
        let outcomes = run(&workshop, &clock, Action::Subscribe, &[1, 2], |_| {});
        assert_eq!(clock.now(), REQUEST_INTERVAL + RESULT_TIMEOUT);
        assert_eq!(outcomes[0].result, Ok(()));
        assert_eq!(
            (outcomes[1].id, &outcomes[1].result),
            (2, &Err(Failure::TimedOut))
        );
    }

    #[test]
    fn failures_are_reported_per_item() {
        let clock = ManualClock::default();
        let mut workshop = FakeWorkshop::new(&clock);
        workshop.failing = vec![2];
        let outcomes = run(&workshop, &clock, Action::Resubscribe, &[1, 2], |_| {});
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
        let outcomes = run(
            &workshop,
            &clock,
            Action::Resubscribe,
            &[7],
            |event| match event {
                Event::Requested(operation, id) => requested.push((operation, id)),
                Event::Finished(outcome) => finished.push(outcome.clone()),
            },
        );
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
        for action in [Action::Subscribe, Action::Unsubscribe, Action::Resubscribe] {
            assert!(run(&workshop, &clock, action, &[], |_| {}).is_empty());
        }
        assert_eq!(clock.now(), Duration::ZERO);
    }
}

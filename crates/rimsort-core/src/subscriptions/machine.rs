//! The steps of each action, as state machines.
//!
//! They only decide what to do next. Whoever drives them carries out the [`Effect`]s
//! in order, and passes on what happens as [`Input`]s. As they do not wait, read the
//! time or talk to Steam themselves, tests can try every order of events.

use std::collections::VecDeque;

use super::{DownloadState, Failure, Operation, Outcome, UNSUBSCRIBE_ATTEMPTS};

/// Something that happened.
#[derive(Debug, Clone, PartialEq, Eq, Hash)]
pub(super) enum Input {
    /// A request ended. It may be from an earlier run.
    Finished(Outcome),
    /// The answer to [`Effect::CheckSubscribed`].
    Subscribed(u64, bool),
    /// The state of the requested download, whether or not it changed.
    Download(DownloadState),
    /// The timer ran out.
    Elapsed,
    /// The caller asked to stop. Can be repeated.
    Stop,
}

/// Something to do.
#[derive(Debug, Clone, PartialEq, Eq, Hash)]
pub(super) enum Effect {
    /// Start an operation, and pass on its result once there is one.
    Request(Operation, u64),
    /// Find out whether Steam considers an item subscribed to.
    CheckSubscribed(u64),
    /// Replace the timer.
    SetTimer(Timer),
    /// Report that a download got further.
    ReportProgress {
        id: u64,
        downloaded: u64,
        total: u64,
    },
    /// Report the end of an operation.
    Report(Outcome),
}

/// What is waited for.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash)]
pub(super) enum Timer {
    /// Steam to fetch the list of subscribed items.
    List,
    /// The time between two requests.
    Request,
    /// Steam to answer.
    Answer,
    /// Steam to act on a request that it has answered.
    Stage,
    /// A download to progress.
    Download,
    /// An item to stay installed.
    Installed,
}

/// The steps of an action.
#[derive(Debug, Clone, PartialEq, Eq, Hash)]
pub(super) enum Machine {
    Batch(Batch),
    Resubscribe(Resubscribe),
}

impl Machine {
    /// Return what to do because of `input`.
    pub(super) fn handle(&mut self, input: Input) -> Vec<Effect> {
        let mut effects = Vec::new();
        match self {
            Self::Batch(batch) => batch.handle(input, &mut effects),
            Self::Resubscribe(resubscribe) => resubscribe.handle(input, &mut effects),
        }
        effects
    }

    /// Return whether nothing more will happen, once every effect is carried out.
    pub(super) fn is_done(&self) -> bool {
        match self {
            Self::Batch(batch) => batch.stage == BatchStage::Done,
            Self::Resubscribe(resubscribe) => resubscribe.stage == Stage::Done,
        }
    }
}

/// Requests with no result yet, oldest first.
#[derive(Debug, Clone, Default, PartialEq, Eq, Hash)]
struct Requests(Vec<(Operation, u64)>);

impl Requests {
    fn send(&mut self, operation: Operation, id: u64, effects: &mut Vec<Effect>) {
        self.0.push((operation, id));
        effects.push(Effect::Request(operation, id));
    }

    /// Report `outcome`, returning false if it answers none of the requests.
    fn finish(&mut self, outcome: &Outcome, effects: &mut Vec<Effect>) -> bool {
        let request = (outcome.operation, outcome.id);
        let Some(index) = self.0.iter().position(|r| *r == request) else {
            return false;
        };
        self.0.remove(index);
        effects.push(Effect::Report(outcome.clone()));
        true
    }

    /// Give up on the results that did not come.
    fn give_up(&mut self, effects: &mut Vec<Effect>) {
        effects.extend(self.0.drain(..).map(|(operation, id)| {
            Effect::Report(Outcome {
                operation,
                id,
                result: Err(match operation {
                    Operation::Download => Failure::DownloadStalled,
                    _ => Failure::TimedOut,
                }),
            })
        }));
    }
}

/// Subscribes to or unsubscribes from many items at once.
#[derive(Debug, Clone, PartialEq, Eq, Hash)]
pub(super) struct Batch {
    operation: Operation,
    left: VecDeque<u64>,
    requests: Requests,
    /// The items that Steam has unsubscribed from in this attempt.
    confirmed: Vec<u64>,
    attempts_left: usize,
    stage: BatchStage,
}

#[derive(Debug, Clone, PartialEq, Eq, Hash)]
enum BatchStage {
    /// Letting Steam fetch its list.
    Listing,
    /// Sending requests, with a pause after each.
    Requesting,
    /// Waiting for the remaining answers.
    Answering,
    /// Letting Steam subscribe again to items on an outdated list.
    Settling,
    /// Finding out whether it did.
    Checking {
        unknown: usize,
        again: VecDeque<u64>,
    },
    Done,
}

impl Batch {
    pub(super) fn subscribe(ids: VecDeque<u64>) -> (Machine, Vec<Effect>) {
        let mut batch = Self::new(Operation::Subscribe, ids);
        let mut effects = Vec::new();
        batch.request_next(&mut effects);
        (Machine::Batch(batch), effects)
    }

    pub(super) fn unsubscribe(ids: VecDeque<u64>) -> (Machine, Vec<Effect>) {
        let batch = Self::new(Operation::Unsubscribe, ids);
        (Machine::Batch(batch), vec![Effect::SetTimer(Timer::List)])
    }

    fn new(operation: Operation, left: VecDeque<u64>) -> Self {
        Self {
            operation,
            left,
            requests: Requests::default(),
            confirmed: Vec::new(),
            attempts_left: UNSUBSCRIBE_ATTEMPTS,
            stage: BatchStage::Listing,
        }
    }

    fn handle(&mut self, input: Input, effects: &mut Vec<Effect>) {
        match (&mut self.stage, input) {
            (_, Input::Finished(outcome)) => {
                if !self.requests.finish(&outcome, effects) {
                    return;
                }
                if outcome.result.is_ok() {
                    self.confirmed.push(outcome.id);
                }
                if self.stage == BatchStage::Answering {
                    if self.requests.0.is_empty() {
                        self.settle(effects);
                    } else {
                        effects.push(Effect::SetTimer(Timer::Answer));
                    }
                }
            }
            (BatchStage::Listing | BatchStage::Requesting, Input::Elapsed) => {
                self.request_next(effects);
            }
            (BatchStage::Answering, Input::Elapsed) => self.settle(effects),
            (BatchStage::Settling, Input::Elapsed) => {
                // Repeating a request that failed or got no answer is no use.
                let confirmed = std::mem::take(&mut self.confirmed);
                if confirmed.is_empty() {
                    return self.finish(effects);
                }
                self.stage = BatchStage::Checking {
                    unknown: confirmed.len(),
                    again: VecDeque::new(),
                };
                effects.extend(confirmed.into_iter().map(Effect::CheckSubscribed));
            }
            (BatchStage::Checking { unknown, again }, Input::Subscribed(id, subscribed)) => {
                *unknown -= 1;
                if subscribed {
                    again.push_back(id);
                }
                if *unknown == 0 {
                    self.left = std::mem::take(again);
                    if self.left.is_empty() || self.attempts_left == 0 {
                        self.finish(effects);
                    } else {
                        self.request_next(effects);
                    }
                }
            }
            _ => {}
        }
    }

    fn request_next(&mut self, effects: &mut Vec<Effect>) {
        if let Some(id) = self.left.pop_front() {
            self.requests.send(self.operation, id, effects);
        }
        if !self.left.is_empty() {
            self.stage = BatchStage::Requesting;
            effects.push(Effect::SetTimer(Timer::Request));
        } else if self.requests.0.is_empty() {
            self.finish(effects);
        } else {
            self.stage = BatchStage::Answering;
            self.attempts_left -= 1;
            effects.push(Effect::SetTimer(Timer::Answer));
        }
    }

    fn settle(&mut self, effects: &mut Vec<Effect>) {
        if self.operation == Operation::Unsubscribe {
            self.stage = BatchStage::Settling;
            effects.push(Effect::SetTimer(Timer::Stage));
        } else {
            self.finish(effects);
        }
    }

    fn finish(&mut self, effects: &mut Vec<Effect>) {
        self.requests.give_up(effects);
        self.stage = BatchStage::Done;
    }
}

/// Unsubscribes from items, subscribes again and downloads them, one by one.
#[derive(Debug, Clone, PartialEq, Eq, Hash)]
pub(super) struct Resubscribe {
    /// Whether to delete the files of each item.
    delete_files: bool,
    left: VecDeque<u64>,
    /// The item that is being worked on.
    id: u64,
    requests: Requests,
    stopping: bool,
    stage: Stage,
}

#[derive(Debug, Clone, PartialEq, Eq, Hash)]
enum Stage {
    /// Letting Steam fetch its list.
    Listing,
    Unsubscribing,
    /// Steam did not answer, but may still unsubscribe. Subscribing again.
    Restoring,
    /// Steam refused for this reason. Finding out whether the item is subscribed to.
    Checking(Failure),
    /// Steam may otherwise subscribe before it has unsubscribed, which leaves the
    /// item subscribed but not downloaded.
    Settling,
    Deleting,
    Subscribing,
    /// Has the last known state of the download.
    Downloading(Option<DownloadState>),
    Done,
}

impl Resubscribe {
    pub(super) fn start(left: VecDeque<u64>, delete_files: bool) -> (Machine, Vec<Effect>) {
        let machine = Self {
            delete_files,
            left,
            id: 0,
            requests: Requests::default(),
            stopping: false,
            stage: Stage::Listing,
        };
        (
            Machine::Resubscribe(machine),
            vec![Effect::SetTimer(Timer::List)],
        )
    }

    fn handle(&mut self, input: Input, effects: &mut Vec<Effect>) {
        match input {
            Input::Finished(outcome) => {
                if self.requests.finish(&outcome, effects) {
                    self.finished(outcome, effects);
                }
            }
            Input::Elapsed => self.elapsed(effects),
            Input::Subscribed(_, subscribed) => {
                if let Stage::Checking(failure) = &self.stage {
                    if subscribed {
                        let failure = failure.clone();
                        self.skip(self.id, failure, effects);
                        self.start_next(effects);
                    } else {
                        // It was not subscribed to in the first place.
                        self.settle(effects);
                    }
                }
            }
            Input::Download(state) => self.download_changed(state, effects),
            Input::Stop => {
                self.stopping = true;
                if let Stage::Downloading(_) = self.stage {
                    self.finish_download(Err(Failure::DownloadLeft), effects);
                    self.skip_rest(effects);
                }
            }
        }
    }

    fn finished(&mut self, outcome: Outcome, effects: &mut Vec<Effect>) {
        match (&self.stage, outcome.result) {
            (Stage::Unsubscribing, Ok(())) => self.settle(effects),
            (Stage::Unsubscribing, Err(failure)) => {
                self.stage = Stage::Checking(failure);
                effects.push(Effect::CheckSubscribed(self.id));
            }
            // If this failed, Steam still downloads the files that are missing.
            (Stage::Deleting, _) => self.subscribe(effects),
            (Stage::Subscribing, _) => self.download(effects),
            (Stage::Downloading(_), _) => self.start_next(effects),
            _ => {}
        }
    }

    fn elapsed(&mut self, effects: &mut Vec<Effect>) {
        match self.stage {
            Stage::Listing => self.start_next(effects),
            Stage::Unsubscribing => {
                self.requests.give_up(effects);
                self.stage = Stage::Restoring;
                self.requests.send(Operation::Subscribe, self.id, effects);
                effects.push(Effect::SetTimer(Timer::Stage));
            }
            Stage::Restoring => {
                self.requests.give_up(effects);
                self.skip(self.id, Failure::TimedOut, effects);
                self.skip_rest(effects);
            }
            Stage::Settling if self.delete_files => {
                self.stage = Stage::Deleting;
                self.requests.send(Operation::Delete, self.id, effects);
            }
            Stage::Settling => self.subscribe(effects),
            Stage::Subscribing => {
                self.requests.give_up(effects);
                self.download(effects);
            }
            // Steam may give no result for an item that is up to date.
            Stage::Downloading(Some(DownloadState::Installed)) => {
                self.finish_download(Ok(()), effects);
                self.start_next(effects);
            }
            Stage::Downloading(_) => {
                self.requests.give_up(effects);
                self.skip_rest(effects);
            }
            Stage::Checking(_) | Stage::Deleting | Stage::Done => {}
        }
    }

    fn download_changed(&mut self, state: DownloadState, effects: &mut Vec<Effect>) {
        let Stage::Downloading(last) = &mut self.stage else {
            return;
        };
        let before = last.replace(state);
        if before == Some(state) {
            return;
        }
        match state {
            DownloadState::Installed => effects.push(Effect::SetTimer(Timer::Installed)),
            DownloadState::Unfinished { downloaded, total } => {
                if before.is_some() {
                    effects.push(Effect::SetTimer(Timer::Download));
                }
                effects.push(Effect::ReportProgress {
                    id: self.id,
                    downloaded,
                    total,
                });
            }
        }
    }

    fn start_next(&mut self, effects: &mut Vec<Effect>) {
        if self.stopping {
            return self.skip_rest(effects);
        }
        let Some(id) = self.left.pop_front() else {
            self.stage = Stage::Done;
            return;
        };
        self.id = id;
        self.stage = Stage::Unsubscribing;
        self.requests.send(Operation::Unsubscribe, id, effects);
        effects.push(Effect::SetTimer(Timer::Answer));
    }

    fn settle(&mut self, effects: &mut Vec<Effect>) {
        self.stage = Stage::Settling;
        effects.push(Effect::SetTimer(Timer::Stage));
    }

    fn subscribe(&mut self, effects: &mut Vec<Effect>) {
        self.stage = Stage::Subscribing;
        self.requests.send(Operation::Subscribe, self.id, effects);
        effects.push(Effect::SetTimer(Timer::Answer));
    }

    fn download(&mut self, effects: &mut Vec<Effect>) {
        self.stage = Stage::Downloading(None);
        self.requests.send(Operation::Download, self.id, effects);
        effects.push(Effect::SetTimer(Timer::Download));
    }

    fn finish_download(&mut self, result: Result<(), Failure>, effects: &mut Vec<Effect>) {
        let outcome = Outcome {
            operation: Operation::Download,
            id: self.id,
            result,
        };
        self.requests.finish(&outcome, effects);
    }

    /// Report that an item was not downloaded without having requested it.
    fn skip(&self, id: u64, failure: Failure, effects: &mut Vec<Effect>) {
        effects.push(Effect::Report(Outcome {
            operation: Operation::Download,
            id,
            result: Err(failure),
        }));
    }

    fn skip_rest(&mut self, effects: &mut Vec<Effect>) {
        for id in std::mem::take(&mut self.left) {
            self.skip(id, Failure::Skipped, effects);
        }
        self.stage = Stage::Done;
    }
}

/// Checks a resubscribe for every order of events, with a Steam that may ignore,
/// refuse or not answer any request.
#[cfg(test)]
mod model {
    use stateright::{Checker, Model, Property};

    use super::*;

    /// An item, as Steam sees it, and whether its files exist.
    #[derive(Debug, Clone, PartialEq, Eq, Hash)]
    struct Item {
        subscribed: bool,
        installed: bool,
        files: bool,
        /// Steam did not act on a request to subscribe.
        refused: bool,
        /// Whether the download was reported to succeed, each time it was reported.
        reports: Vec<bool>,
    }

    #[derive(Debug, Clone, PartialEq, Eq, Hash)]
    struct State {
        machine: Machine,
        effects: VecDeque<Effect>,
        timer: bool,
        downloading: Option<u64>,
        /// Requests that Steam has yet to handle.
        requests: VecDeque<(Operation, u64)>,
        answers: VecDeque<Outcome>,
        items: Vec<Item>,
        deleted_while_subscribed: bool,
    }

    #[derive(Debug, Clone, PartialEq)]
    enum Step {
        /// Carry out the next effect, which can fail for some.
        CarryOut {
            succeeds: bool,
        },
        /// Steam handles the next request.
        Handle {
            acts: bool,
            answers: bool,
        },
        Deliver,
        CheckDownload,
        Elapse,
        Stop,
    }

    impl State {
        fn new(subscribed: &[bool]) -> Self {
            let (machine, effects) =
                Resubscribe::start((0..).take(subscribed.len()).collect(), true);
            Self {
                machine,
                effects: effects.into(),
                timer: false,
                downloading: None,
                requests: VecDeque::new(),
                answers: VecDeque::new(),
                items: subscribed
                    .iter()
                    .map(|&subscribed| Item {
                        subscribed,
                        installed: subscribed,
                        files: subscribed,
                        refused: false,
                        reports: Vec::new(),
                    })
                    .collect(),
                deleted_while_subscribed: false,
            }
        }

        fn item(&mut self, id: u64) -> &mut Item {
            &mut self.items[usize::try_from(id).unwrap()]
        }

        fn tell(&mut self, input: Input) {
            self.effects.extend(self.machine.handle(input));
        }

        fn carry_out(&mut self, effect: Effect, succeeds: bool) {
            let result = if succeeds {
                Ok(())
            } else {
                Err(Failure::DownloadRefused)
            };
            match effect {
                Effect::Request(operation @ Operation::Delete, id) => {
                    self.deleted_while_subscribed |= self.item(id).subscribed;
                    self.item(id).files = !succeeds;
                    self.tell(Input::Finished(Outcome {
                        operation,
                        id,
                        result,
                    }));
                }
                Effect::Request(operation @ Operation::Download, id) if !succeeds => {
                    self.tell(Input::Finished(Outcome {
                        operation,
                        id,
                        result,
                    }));
                }
                Effect::Request(operation, id) => {
                    if operation == Operation::Download {
                        self.downloading = Some(id);
                    }
                    self.requests.push_back((operation, id));
                }
                Effect::CheckSubscribed(id) => {
                    let subscribed = self.item(id).subscribed;
                    self.tell(Input::Subscribed(id, subscribed));
                }
                Effect::SetTimer(_) => self.timer = true,
                Effect::ReportProgress { .. } => {}
                Effect::Report(outcome) => {
                    if outcome.operation == Operation::Download {
                        self.downloading = None;
                        self.item(outcome.id).reports.push(outcome.result.is_ok());
                    }
                }
            }
        }

        fn handle_request(&mut self, acts: bool, answers: bool) {
            let Some((operation, id)) = self.requests.pop_front() else {
                return;
            };
            let item = self.item(id);
            match operation {
                Operation::Subscribe if acts => item.subscribed = true,
                Operation::Subscribe => item.refused = true,
                Operation::Unsubscribe if acts => {
                    item.subscribed = false;
                    item.installed = false;
                }
                Operation::Download if acts => {
                    item.installed = true;
                    item.files = true;
                }
                _ => {}
            }
            if answers {
                self.answers.push_back(Outcome {
                    operation,
                    id,
                    result: if acts {
                        Ok(())
                    } else {
                        Err(Failure::Steam(String::new()))
                    },
                });
            }
        }

        /// Whether nothing will change any more.
        fn is_over(&self) -> bool {
            self.machine.is_done() && self.effects.is_empty() && self.requests.is_empty()
        }
    }

    /// Whether each item is subscribed to at first.
    struct Resubscribing(Vec<bool>);

    impl Model for Resubscribing {
        type State = State;
        type Action = Step;

        fn init_states(&self) -> Vec<State> {
            vec![State::new(&self.0)]
        }

        fn actions(&self, state: &State, steps: &mut Vec<Step>) {
            if !state.requests.is_empty() {
                for (acts, answers) in [(true, true), (true, false), (false, true), (false, false)]
                {
                    steps.push(Step::Handle { acts, answers });
                }
            }
            if let Some(effect) = state.effects.front() {
                steps.push(Step::CarryOut { succeeds: true });
                if let Effect::Request(Operation::Delete | Operation::Download, _) = effect {
                    steps.push(Step::CarryOut { succeeds: false });
                }
            } else if !state.machine.is_done() {
                if !state.answers.is_empty() {
                    steps.push(Step::Deliver);
                }
                if state.downloading.is_some() {
                    steps.push(Step::CheckDownload);
                }
                if state.timer {
                    steps.push(Step::Elapse);
                }
                steps.push(Step::Stop);
            }
        }

        fn next_state(&self, last: &State, step: Step) -> Option<State> {
            let mut state = last.clone();
            match step {
                Step::CarryOut { succeeds } => {
                    let effect = state.effects.pop_front()?;
                    state.carry_out(effect, succeeds);
                }
                Step::Handle { acts, answers } => state.handle_request(acts, answers),
                Step::Deliver => {
                    let answer = state.answers.pop_front()?;
                    state.tell(Input::Finished(answer));
                }
                Step::CheckDownload => {
                    let id = state.downloading?;
                    let download = if state.item(id).installed {
                        DownloadState::Installed
                    } else {
                        DownloadState::Unfinished {
                            downloaded: 0,
                            total: 0,
                        }
                    };
                    state.tell(Input::Download(download));
                }
                Step::Elapse => {
                    state.timer = false;
                    state.tell(Input::Elapsed);
                }
                Step::Stop => state.tell(Input::Stop),
            }
            Some(state)
        }

        fn properties(&self) -> Vec<Property<Self>> {
            vec![
                Property::always(
                    "files are only deleted while unsubscribed",
                    |_, state: &State| !state.deleted_while_subscribed,
                ),
                Property::always("it does not get stuck", |_, state: &State| {
                    state.timer || !state.effects.is_empty() || state.machine.is_done()
                }),
                Property::always(
                    "items stay subscribed unless Steam refuses",
                    |model: &Self, state: &State| {
                        !state.is_over()
                            || state.items.iter().zip(&model.0).all(|(item, &subscribed)| {
                                item.subscribed || item.refused || !subscribed
                            })
                    },
                ),
                Property::always("every item is reported once", |_, state: &State| {
                    !state.is_over() || state.items.iter().all(|item| item.reports.len() == 1)
                }),
                Property::always(
                    "items reported as downloaded have files",
                    |_, state: &State| {
                        !state.is_over()
                            || state
                                .items
                                .iter()
                                .all(|item| item.files || !item.reports.contains(&true))
                    },
                ),
                Property::sometimes("everything is downloaded", |_, state: &State| {
                    state.is_over() && state.items.iter().all(|item| item.reports == [true])
                }),
                Property::sometimes("an item is left unsubscribed", |_, state: &State| {
                    state.is_over() && state.items.iter().any(|item| !item.subscribed)
                }),
            ]
        }
    }

    #[test]
    fn resubscribing_is_safe_in_any_order_of_events() {
        for subscribed in [vec![true, true], vec![false, true]] {
            let checker = Resubscribing(subscribed).checker().spawn_bfs().join();
            checker.assert_properties();
        }
    }
}

//! `ISteamUGC::GetAppDependencies`, which the `steamworks` crate only exposes
//! as a raw binding.
//!
//! [`RawSteam`] is the boundary: its real implementation, [`LiveSteam`], only
//! forwards to Steam, and all handling of the memory Steam hands back is in
//! [`query`]. Miri cannot call Steam, so the tests run [`query`] against a
//! fake that allocates and frees memory the way Steam does.

#![allow(unsafe_code)]

use std::collections::VecDeque;
use std::ffi::{c_int, c_void};
use std::fmt;
use std::marker::PhantomData;
use std::mem::{MaybeUninit, size_of};
use std::num::NonZeroUsize;
use std::ops::ControlFlow;
use std::ptr::{NonNull, addr_of};
use std::time::Duration;

use steamworks::{Client, sys};

use rimsort_core::clock::Clock;

const COMPLETED_ID: c_int = sys::SteamAPICallCompleted_t_k_iCallback as c_int;
const COMPLETED_SIZE: usize = size_of::<sys::SteamAPICallCompleted_t>();
const RESULT_ID: c_int = sys::GetAppDependenciesResult_t_k_iCallback as c_int;
const RESULT_SIZE: usize = size_of::<sys::GetAppDependenciesResult_t>();
const RESULT_OK: i32 = sys::EResult::k_EResultOK as i32;

/// Fewest requests in a row to time out before Steam counts as unresponsive.
const MIN_TIMEOUTS: usize = 3;

/// Error codes that ask to try again later.
const REFUSALS: [i32; 4] = [
    sys::EResult::k_EResultBusy as i32,
    sys::EResult::k_EResultServiceUnavailable as i32,
    sys::EResult::k_EResultLimitExceeded as i32,
    sys::EResult::k_EResultRateLimitExceeded as i32,
];
/// How long to send nothing after Steam refuses a request. Doubles with each pause
/// until Steam accepts one again.
const FIRST_PAUSE: Duration = Duration::from_secs(5);
/// How many pauses in a row to make before giving up, about 5 minutes in total.
const MAX_PAUSES: u32 = 6;

/// How to pace a query for many items.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct QueryOptions {
    /// How many requests may await an answer at once.
    pub max_in_flight: NonZeroUsize,
    /// How long to wait for the answer to each request.
    pub timeout: Duration,
    /// Time between checks for answers. As new requests are only sent after a
    /// check, this also limits how fast they are sent.
    pub poll_interval: Duration,
}

/// Why an item's app dependencies could not be read.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum QueryError {
    /// Steam has not answered earlier subscription requests, whose results
    /// this query would discard.
    Busy,
    /// Steam did not accept the request.
    NotSent,
    /// The request failed before reaching the Workshop.
    CallFailed,
    /// Steam answered with something other than app dependencies.
    UnexpectedResult,
    /// Steam answered with this `EResult` error code.
    Steam(i32),
    /// Steam did not answer in time.
    TimedOut,
    /// Steam stopped answering, so the remaining items have no result.
    Unresponsive,
    /// Steam kept refusing requests, so the remaining items have no result.
    Refused,
}

impl QueryError {
    /// Whether the same request may succeed later.
    fn is_refusal(self) -> bool {
        match self {
            Self::NotSent => true,
            Self::Steam(code) => REFUSALS.contains(&code),
            _ => false,
        }
    }
}

/// Progress of a query.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum QueryEvent {
    /// The query for this item ended.
    Finished(u64, Result<Vec<u32>, QueryError>),
    /// Steam refused a request, so none are sent for this long.
    Paused(Duration),
}

impl fmt::Display for QueryError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::Busy => write!(f, "Steam is still processing subscription requests"),
            Self::NotSent => write!(f, "Steam did not accept the request"),
            Self::CallFailed => write!(f, "the request to Steam failed"),
            Self::UnexpectedResult => write!(f, "Steam returned an unexpected result"),
            Self::Steam(code) => write!(f, "Steam returned error code {code}"),
            Self::TimedOut => write!(f, "Steam did not answer in time"),
            Self::Unresponsive => write!(f, "Steam stopped answering"),
            Self::Refused => write!(f, "Steam kept refusing requests"),
        }
    }
}

impl std::error::Error for QueryError {}

/// The raw Steam calls behind [`query`].
///
/// # Safety
///
/// When `next_callback` returns a message, its `m_pubParam` must point to
/// `m_cubParam` readable, initialised bytes until `free_last_callback` is
/// called. `call_result` must write nothing outside `result`, and only
/// initialised bytes to it.
unsafe trait RawSteam {
    /// Send a request, returning its handle, or `k_uAPICallInvalid`.
    fn request_app_dependencies(&self, id: u64) -> sys::SteamAPICall_t;
    /// Let Steam queue any new callbacks.
    fn run_frame(&self);
    /// Take the next queued callback.
    ///
    /// # Safety
    ///
    /// The previous callback must have been freed.
    unsafe fn next_callback(&self) -> Option<sys::CallbackMsg_t>;
    /// Free the callback that `next_callback` returned.
    ///
    /// # Safety
    ///
    /// There must be one, and its data must not be used afterwards.
    unsafe fn free_last_callback(&self);
    /// Fetch the result of a finished call, returning whether it was written.
    /// `failed` is set if the call itself failed.
    fn call_result(
        &self,
        call: sys::SteamAPICall_t,
        result: &mut MaybeUninit<sys::GetAppDependenciesResult_t>,
        failed: &mut bool,
    ) -> bool;
}

/// The running Steam client.
struct LiveSteam<'a> {
    pipe: sys::HSteamPipe,
    ugc: NonNull<sys::ISteamUGC>,
    /// Keeps the Steamworks API initialised.
    _client: PhantomData<&'a Client>,
}

impl<'a> LiveSteam<'a> {
    /// Returns `None` if Steam does not provide the Workshop interface.
    fn new(_client: &'a Client) -> Option<Self> {
        // SAFETY: `_client` proves that the API is initialised.
        let ugc = unsafe { sys::SteamAPI_SteamUGC_v021() };
        // SAFETY: as above.
        let pipe = unsafe { sys::SteamAPI_GetHSteamPipe() };
        Some(Self {
            pipe,
            ugc: NonNull::new(ugc)?,
            _client: PhantomData,
        })
    }
}

// SAFETY: this is the contract of Steam's manual dispatch API, which
// `Client::init` selects. `call_result` passes the true size of its buffer.
unsafe impl RawSteam for LiveSteam<'_> {
    fn request_app_dependencies(&self, id: u64) -> sys::SteamAPICall_t {
        // SAFETY: `ugc` is valid while the API is initialised.
        unsafe { sys::SteamAPI_ISteamUGC_GetAppDependencies(self.ugc.as_ptr(), id) }
    }

    fn run_frame(&self) {
        // SAFETY: `pipe` is valid while the API is initialised.
        unsafe { sys::SteamAPI_ManualDispatch_RunFrame(self.pipe) }
    }

    unsafe fn next_callback(&self) -> Option<sys::CallbackMsg_t> {
        let mut message = sys::CallbackMsg_t {
            m_hSteamUser: 0,
            m_iCallback: 0,
            m_pubParam: std::ptr::null_mut(),
            m_cubParam: 0,
        };
        // SAFETY: `pipe` is valid, `message` is writable, and the caller has
        // freed the previous callback.
        let found =
            unsafe { sys::SteamAPI_ManualDispatch_GetNextCallback(self.pipe, &mut message) };
        found.then_some(message)
    }

    unsafe fn free_last_callback(&self) {
        // SAFETY: `pipe` is valid, and the caller has a callback to free.
        unsafe { sys::SteamAPI_ManualDispatch_FreeLastCallback(self.pipe) }
    }

    fn call_result(
        &self,
        call: sys::SteamAPICall_t,
        result: &mut MaybeUninit<sys::GetAppDependenciesResult_t>,
        failed: &mut bool,
    ) -> bool {
        // SAFETY: `pipe` is valid, and `result` is writable for `RESULT_SIZE`.
        unsafe {
            sys::SteamAPI_ManualDispatch_GetAPICallResult(
                self.pipe,
                call,
                result.as_mut_ptr().cast::<c_void>(),
                RESULT_SIZE as c_int,
                RESULT_ID,
                failed,
            )
        }
    }
}

/// A callback taken from Steam's queue, freed when dropped.
struct Callback<'a, S: RawSteam> {
    steam: &'a S,
    message: sys::CallbackMsg_t,
}

impl<'a, S: RawSteam> Callback<'a, S> {
    /// Take the next callback. `&mut` keeps a second one from being taken
    /// before the first is freed.
    fn next(steam: &'a mut S) -> Option<Self> {
        // SAFETY: a previous `Callback` would still borrow `steam` mutably, so
        // it has been dropped, which freed it.
        let message = unsafe { steam.next_callback() }?;
        Some(Self { steam, message })
    }

    /// The finished call this callback announces, if that is what it is.
    fn completed_call(&self) -> Option<sys::SteamAPICallCompleted_t> {
        let data = self
            .message
            .m_pubParam
            .cast::<sys::SteamAPICallCompleted_t>();
        let size = usize::try_from(self.message.m_cubParam).ok()?;
        if self.message.m_iCallback != COMPLETED_ID || size < COMPLETED_SIZE || data.is_null() {
            return None;
        }
        // SAFETY: Steam provides `size` bytes, enough for this plain struct,
        // until the callback is freed. They may not be aligned for it.
        Some(unsafe { data.read_unaligned() })
    }
}

impl<S: RawSteam> Drop for Callback<'_, S> {
    fn drop(&mut self) {
        // SAFETY: this is the last callback taken, and nothing keeps a pointer
        // to its data.
        unsafe { self.steam.free_last_callback() }
    }
}

/// Ask the Steam client which apps each Workshop item requires. See [`query`].
pub(crate) fn query_steam(
    client: &Client,
    clock: &impl Clock,
    ids: &[u64],
    options: &QueryOptions,
    on_event: impl FnMut(QueryEvent) -> ControlFlow<()>,
) -> Result<(), QueryError> {
    let mut steam = LiveSteam::new(client).ok_or(QueryError::NotSent)?;
    query(&mut steam, clock, ids, options, on_event)
}

/// A request that Steam has not answered.
struct Request {
    call: sys::SteamAPICall_t,
    id: u64,
    deadline: Duration,
}

/// Query every item in `ids`, passing each result to `on_event` as it arrives,
/// in any order, until that returns `Break`.
///
/// If Steam refuses a request, such as for exceeding a rate limit, the item goes
/// to the back of the queue and nothing is sent for a while. After that, a single
/// request at a time tests whether Steam accepts them again.
///
/// Fails if Steam stops answering or keeps refusing, leaving items without a result.
fn query<S: RawSteam>(
    steam: &mut S,
    clock: &impl Clock,
    ids: &[u64],
    options: &QueryOptions,
    mut on_event: impl FnMut(QueryEvent) -> ControlFlow<()>,
) -> Result<(), QueryError> {
    let limit = options.max_in_flight.get();
    let mut waiting: VecDeque<u64> = ids.iter().copied().collect();
    // Oldest first, and so also in order of their deadlines.
    let mut in_flight: Vec<Request> = Vec::new();
    let mut timeouts = 0;
    // Pauses since Steam last accepted a request, and when the latest one ends.
    let mut pauses = 0;
    let mut resume = Duration::ZERO;
    loop {
        let mut refused = false;
        let window = if pauses > 0 { 1 } else { limit };
        while clock.now() >= resume
            && in_flight.len() < window
            && let Some(id) = waiting.pop_front()
        {
            let call = steam.request_app_dependencies(id);
            if call != sys::k_uAPICallInvalid {
                in_flight.push(Request {
                    call,
                    id,
                    deadline: clock.now() + options.timeout,
                });
            } else {
                waiting.push_back(id);
                refused = true;
                break;
            }
        }
        if in_flight.is_empty() && waiting.is_empty() {
            return Ok(());
        }

        steam.run_frame();
        while let Some(callback) = Callback::next(steam) {
            // Skips answers to requests that already timed out.
            if let Some(completed) = callback.completed_call()
                && let Some(index) = in_flight
                    .iter()
                    .position(|request| request.call == completed.m_hAsyncCall)
            {
                let request = in_flight.remove(index);
                timeouts = 0;
                let result = read_result(callback.steam, &completed);
                if result.as_ref().is_err_and(|error| error.is_refusal()) {
                    waiting.push_back(request.id);
                    refused = true;
                    continue;
                }
                pauses = 0;
                if on_event(QueryEvent::Finished(request.id, result)).is_break() {
                    return Ok(());
                }
            }
        }

        let now = clock.now();
        let expired = in_flight.partition_point(|request| request.deadline <= now);
        for request in in_flight.drain(..expired) {
            timeouts += 1;
            let result = Err(QueryError::TimedOut);
            if on_event(QueryEvent::Finished(request.id, result)).is_break() {
                return Ok(());
            }
        }
        if timeouts >= limit.max(MIN_TIMEOUTS) && !waiting.is_empty() {
            return Err(QueryError::Unresponsive);
        }
        // Requests sent before a pause may be refused during it.
        if refused && now >= resume {
            if pauses == MAX_PAUSES {
                return Err(QueryError::Refused);
            }
            let pause = FIRST_PAUSE * 2u32.pow(pauses);
            pauses += 1;
            resume = now + pause;
            if on_event(QueryEvent::Paused(pause)).is_break() {
                return Ok(());
            }
        }
        // Refill the window at once if requests expired, or wait for answers or
        // the end of the pause.
        let next = in_flight.first().map(|oldest| oldest.deadline);
        let next = next.or((now < resume).then_some(resume));
        if let Some(next) = next {
            clock.sleep(options.poll_interval.min(next - now));
        }
    }
}

/// Fetch and decode the result of a finished `GetAppDependencies` call.
fn read_result<S: RawSteam>(
    steam: &S,
    completed: &sys::SteamAPICallCompleted_t,
) -> Result<Vec<u32>, QueryError> {
    let mut result = MaybeUninit::<sys::GetAppDependenciesResult_t>::zeroed();
    let mut failed = false;
    let written = steam.call_result(completed.m_hAsyncCall, &mut result, &mut failed);
    if failed {
        return Err(QueryError::CallFailed);
    }
    if !written
        || completed.m_iCallback != RESULT_ID
        || completed.m_cubParam as usize != RESULT_SIZE
    {
        return Err(QueryError::UnexpectedResult);
    }

    // Read fields one by one: Steam can return an `EResult` that the bindings
    // do not know, and such a value must never exist as the Rust enum. The
    // struct is also packed on some platforms, so its fields may be unaligned.
    let result = result.as_ptr();
    // SAFETY: `result` points to a live buffer of this type.
    let code = unsafe { addr_of!((*result).m_eResult) }.cast::<i32>();
    // SAFETY: the buffer is initialised, and `EResult` is 4 bytes wide.
    let code = unsafe { code.read_unaligned() };
    if code != RESULT_OK {
        return Err(QueryError::Steam(code));
    }
    // SAFETY: as for `m_eResult`.
    let count = unsafe { addr_of!((*result).m_nNumAppDependencies) };
    // SAFETY: the buffer is initialised, and any bit pattern is a valid `u32`.
    let count = unsafe { count.read_unaligned() };
    // SAFETY: as for `m_eResult`.
    let apps = unsafe { addr_of!((*result).m_rgAppIDs) };
    // SAFETY: as for `m_nNumAppDependencies`.
    let apps = unsafe { apps.read_unaligned() };
    Ok(apps.into_iter().take(count as usize).collect())
}

#[cfg(test)]
mod tests {
    use std::cell::{Cell, RefCell};
    use std::collections::{BTreeMap, VecDeque};

    use proptest::prelude::*;

    use super::*;
    use rimsort_core::clock::ManualClock;

    const CALL: sys::SteamAPICall_t = 42;
    const TIMEOUT: Duration = Duration::from_secs(10);
    const POLL_INTERVAL: Duration = Duration::from_millis(200);

    fn options(max_in_flight: usize) -> QueryOptions {
        QueryOptions {
            max_in_flight: NonZeroUsize::new(max_in_flight).unwrap(),
            timeout: TIMEOUT,
            poll_interval: POLL_INTERVAL,
        }
    }

    /// A callback as Steam would queue it: an ID and its data.
    type Queued = (c_int, Vec<u8>);

    /// What `call_result` answers.
    #[derive(Debug, Clone)]
    struct Answer {
        code: i32,
        apps: Vec<u32>,
        count: u32,
        failed: bool,
        written: bool,
    }

    impl Answer {
        fn apps(apps: &[u32]) -> Self {
            Self {
                code: RESULT_OK,
                apps: apps.to_vec(),
                count: apps.len() as u32,
                failed: false,
                written: true,
            }
        }
    }

    /// Hands out callbacks the way Steam does: each is a separate allocation
    /// of exactly the advertised size, with no particular alignment, that
    /// `free_last_callback` really frees. Under Miri, touching one after that
    /// or outside its bounds is an error, and so is leaking one.
    struct FakeSteam {
        /// Handle of the next request; later ones count up from it.
        call: Cell<sys::SteamAPICall_t>,
        requested: RefCell<Vec<u64>>,
        /// Callbacks that each `run_frame` adds to the queue.
        frames: RefCell<VecDeque<Vec<Queued>>>,
        queue: RefCell<VecDeque<Queued>>,
        current: Cell<Option<*mut [u8]>>,
        taken: Cell<usize>,
        freed: Cell<usize>,
        answer: Answer,
        fetched: RefCell<Vec<sys::SteamAPICall_t>>,
        /// Answer every request on the next frame, refusing these ones, counting
        /// from 0, with this code.
        refuse: Option<(std::ops::Range<u64>, i32)>,
        /// The pauses made by the last `query_all`.
        pauses: Vec<Duration>,
    }

    impl FakeSteam {
        fn new(frames: Vec<Vec<Queued>>, answer: Answer) -> Self {
            Self {
                call: Cell::new(CALL),
                requested: RefCell::default(),
                frames: RefCell::new(frames.into()),
                queue: RefCell::default(),
                current: Cell::new(None),
                taken: Cell::new(0),
                freed: Cell::new(0),
                answer,
                fetched: RefCell::default(),
                refuse: None,
                pauses: Vec::new(),
            }
        }

        /// Query one item.
        fn query(&mut self) -> Result<Vec<u32>, QueryError> {
            let (mut results, end) = self.query_all(&[1], 1);
            assert_eq!(end, Ok(()));
            assert_eq!(results.len(), 1);
            results.remove(0).1
        }

        /// Query `ids`, returning the results in the order they arrived.
        #[allow(clippy::type_complexity)]
        fn query_all(
            &mut self,
            ids: &[u64],
            max_in_flight: usize,
        ) -> (
            Vec<(u64, Result<Vec<u32>, QueryError>)>,
            Result<(), QueryError>,
        ) {
            let mut results = Vec::new();
            let mut pauses = Vec::new();
            let clock = ManualClock::default();
            let end = query(self, &clock, ids, &options(max_in_flight), |event| {
                match event {
                    QueryEvent::Finished(id, result) => results.push((id, result)),
                    QueryEvent::Paused(pause) => pauses.push(pause),
                }
                ControlFlow::Continue(())
            });
            self.pauses = pauses;
            self.assert_all_freed();
            (results, end)
        }

        fn assert_all_freed(&self) {
            assert_eq!(self.taken, self.freed, "every callback must be freed");
            assert!(self.current.get().is_none());
        }
    }

    // SAFETY: `m_pubParam` points to a live allocation of `m_cubParam`
    // initialised bytes until it is freed, and `call_result` writes only
    // within `result`.
    unsafe impl RawSteam for FakeSteam {
        fn request_app_dependencies(&self, id: u64) -> sys::SteamAPICall_t {
            self.requested.borrow_mut().push(id);
            let call = self.call.get();
            if call != sys::k_uAPICallInvalid {
                self.call.set(call + 1);
                if self.refuse.is_some() {
                    let answer = completed(call, RESULT_ID, RESULT_SIZE);
                    self.queue.borrow_mut().push_back(answer);
                }
            }
            call
        }

        fn run_frame(&self) {
            let frame = self.frames.borrow_mut().pop_front().unwrap_or_default();
            self.queue.borrow_mut().extend(frame);
        }

        unsafe fn next_callback(&self) -> Option<sys::CallbackMsg_t> {
            assert!(self.current.get().is_none(), "the last one was not freed");
            let (id, data) = self.queue.borrow_mut().pop_front()?;
            self.taken.set(self.taken.get() + 1);
            let size = data.len();
            let data = Box::into_raw(data.into_boxed_slice());
            self.current.set(Some(data));
            Some(sys::CallbackMsg_t {
                m_hSteamUser: 1,
                m_iCallback: id,
                m_pubParam: data.cast(),
                m_cubParam: size as c_int,
            })
        }

        unsafe fn free_last_callback(&self) {
            let data = self.current.take().expect("nothing to free");
            // SAFETY: it came from `Box::into_raw`, and `take` ensures that it
            // is freed once.
            drop(unsafe { Box::from_raw(data) });
            self.freed.set(self.freed.get() + 1);
        }

        fn call_result(
            &self,
            call: sys::SteamAPICall_t,
            result: &mut MaybeUninit<sys::GetAppDependenciesResult_t>,
            failed: &mut bool,
        ) -> bool {
            assert!(
                (CALL..self.call.get()).contains(&call),
                "only our own calls may be fetched"
            );
            let mut fetched = self.fetched.borrow_mut();
            assert!(!fetched.contains(&call), "a call may be fetched once");
            fetched.push(call);
            *failed = self.answer.failed;
            if !self.answer.written {
                return false;
            }
            let mut apps = [0; 32];
            apps[..self.answer.apps.len()].copy_from_slice(&self.answer.apps);
            let result = result.as_mut_ptr();
            // SAFETY: `result` is writable. The code is written as an integer
            // because, like Steam's, it need not be a known `EResult`.
            let code = unsafe { std::ptr::addr_of_mut!((*result).m_eResult) }.cast::<i32>();
            // SAFETY: as above.
            unsafe {
                code.write_unaligned(match &self.refuse {
                    Some((calls, code)) if calls.contains(&(call - CALL)) => *code,
                    _ => self.answer.code,
                });
            };
            // SAFETY: as above.
            let app_ids = unsafe { std::ptr::addr_of_mut!((*result).m_rgAppIDs) };
            // SAFETY: as above.
            unsafe { app_ids.write_unaligned(apps) };
            // SAFETY: as above.
            let count = unsafe { std::ptr::addr_of_mut!((*result).m_nNumAppDependencies) };
            // SAFETY: as above.
            unsafe { count.write_unaligned(self.answer.count) };
            true
        }
    }

    /// The bytes of a `SteamAPICallCompleted_t`, padded to its size here.
    fn completed(call: u64, id: c_int, size: usize) -> Queued {
        let mut data = Vec::new();
        data.extend(call.to_ne_bytes());
        data.extend(id.to_ne_bytes());
        data.extend((size as u32).to_ne_bytes());
        data.resize(COMPLETED_SIZE, 0);
        (COMPLETED_ID, data)
    }

    fn ours() -> Queued {
        completed(CALL, RESULT_ID, RESULT_SIZE)
    }

    #[test]
    fn returns_the_app_ids() {
        let all: Vec<u32> = (1..=32).collect();
        for apps in [&[][..], &[294_100], &all] {
            let mut steam = FakeSteam::new(vec![vec![ours()]], Answer::apps(apps));
            assert_eq!(steam.query().as_deref(), Ok(apps));
        }
    }

    #[test]
    fn a_count_beyond_the_array_is_capped() {
        let mut answer = Answer::apps(&[7; 32]);
        answer.count = u32::MAX;
        let mut steam = FakeSteam::new(vec![vec![ours()]], answer);
        assert_eq!(steam.query(), Ok(vec![7; 32]));
    }

    #[test]
    fn error_codes_are_returned_even_if_unknown() {
        for code in [0, 2, 9_999, -1] {
            let mut answer = Answer::apps(&[1]);
            answer.code = code;
            let mut steam = FakeSteam::new(vec![vec![ours()]], answer);
            assert_eq!(steam.query(), Err(QueryError::Steam(code)));
        }
    }

    #[test]
    fn failed_calls_are_errors() {
        let mut answer = Answer::apps(&[1]);
        answer.failed = true;
        let mut steam = FakeSteam::new(vec![vec![ours()]], answer.clone());
        assert_eq!(steam.query(), Err(QueryError::CallFailed));

        answer.failed = false;
        answer.written = false;
        let mut steam = FakeSteam::new(vec![vec![ours()]], answer);
        assert_eq!(steam.query(), Err(QueryError::UnexpectedResult));
    }

    #[test]
    fn results_of_another_type_or_size_are_rejected() {
        for callback in [
            completed(CALL, RESULT_ID + 1, RESULT_SIZE),
            completed(CALL, RESULT_ID, RESULT_SIZE - 1),
            completed(CALL, RESULT_ID, RESULT_SIZE + 1),
        ] {
            let mut steam = FakeSteam::new(vec![vec![callback]], Answer::apps(&[1]));
            assert_eq!(steam.query(), Err(QueryError::UnexpectedResult));
        }
    }

    #[test]
    fn other_callbacks_are_freed_and_skipped() {
        let truncated = (COMPLETED_ID, ours().1[..COMPLETED_SIZE - 1].to_vec());
        let frames = vec![
            vec![(101, vec![1, 2, 3]), (COMPLETED_ID, vec![]), truncated],
            vec![],
            vec![completed(CALL + 1, RESULT_ID, RESULT_SIZE), ours()],
        ];
        let mut steam = FakeSteam::new(frames, Answer::apps(&[5]));
        assert_eq!(steam.query(), Ok(vec![5]));
        assert_eq!(steam.freed.get(), 5);
    }

    #[test]
    fn gives_up_at_the_timeout() {
        let mut steam = FakeSteam::new(vec![], Answer::apps(&[1]));
        let clock = ManualClock::default();
        let mut results = Vec::new();
        let end = query(&mut steam, &clock, &[1], &options(1), |event| {
            results.push(event);
            ControlFlow::Continue(())
        });
        assert_eq!(end, Ok(()));
        assert_eq!(
            results,
            [QueryEvent::Finished(1, Err(QueryError::TimedOut))]
        );
        assert_eq!(clock.now(), TIMEOUT);
        assert!(steam.fetched.borrow().is_empty());
    }

    #[test]
    fn gives_up_if_requests_cannot_be_sent() {
        let mut steam = FakeSteam::new(vec![], Answer::apps(&[1]));
        steam.call.set(sys::k_uAPICallInvalid);
        let ids: Vec<u64> = (0..100).collect();
        assert_eq!(
            steam.query_all(&ids, 16),
            (vec![], Err(QueryError::Refused))
        );
        assert_eq!(steam.requested.borrow().len(), MAX_PAUSES as usize + 1);
        assert_eq!(steam.taken.get(), 0);
    }

    /// Query 100 items, up to 4 at once, while Steam refuses `calls` with `code`.
    #[allow(clippy::type_complexity)]
    fn query_refused(
        calls: std::ops::Range<u64>,
        code: i32,
    ) -> (
        FakeSteam,
        Vec<(u64, Result<Vec<u32>, QueryError>)>,
        Result<(), QueryError>,
    ) {
        let mut steam = FakeSteam::new(vec![], Answer::apps(&[5]));
        steam.refuse = Some((calls, code));
        let ids: Vec<u64> = (0..100).collect();
        let (results, end) = steam.query_all(&ids, 4);
        (steam, results, end)
    }

    #[test]
    fn refused_items_are_queried_again_after_a_pause() {
        for code in REFUSALS {
            // A full window, and then the first two single requests.
            let (steam, mut results, end) = query_refused(8..14, code);
            assert_eq!(end, Ok(()));
            assert_eq!(steam.pauses, [1, 2, 4].map(|n| FIRST_PAUSE * n));
            assert_eq!(steam.requested.borrow().len(), 106);
            results.sort_by_key(|(id, _)| *id);
            let expected: Vec<_> = (0..100).map(|id| (id, Ok(vec![5]))).collect();
            assert_eq!(results, expected);
        }
    }

    #[test]
    fn gives_up_if_steam_keeps_refusing() {
        let (steam, results, end) = query_refused(8..u64::MAX, REFUSALS[3]);
        assert_eq!(end, Err(QueryError::Refused));
        assert_eq!(results.len(), 8);
        assert_eq!(steam.pauses.len(), MAX_PAUSES as usize);
        // The refused window, and one request after each pause.
        let requested = steam.requested.borrow().len();
        assert_eq!(requested, 8 + 4 + MAX_PAUSES as usize);
    }

    #[test]
    fn other_errors_do_not_pause() {
        let (steam, results, end) = query_refused(0..u64::MAX, 2);
        assert_eq!((results.len(), end), (100, Ok(())));
        assert!(steam.pauses.is_empty());
    }

    /// The answer to the `n`th request, counting from 0.
    fn answer_to(n: u64) -> Queued {
        completed(CALL + n, RESULT_ID, RESULT_SIZE)
    }

    #[test]
    fn answers_are_matched_to_their_items_in_any_order() {
        let frames = vec![vec![answer_to(2), answer_to(0)], vec![answer_to(1)]];
        let mut steam = FakeSteam::new(frames, Answer::apps(&[5]));
        let (results, end) = steam.query_all(&[10, 11, 12], 3);
        assert_eq!(end, Ok(()));
        let apps = || Ok(vec![5]);
        assert_eq!(results, [(12, apps()), (10, apps()), (11, apps())]);
    }

    #[test]
    fn repeated_answers_are_ignored() {
        let frames = vec![
            vec![answer_to(0), answer_to(0)],
            vec![answer_to(0), answer_to(1)],
        ];
        let mut steam = FakeSteam::new(frames, Answer::apps(&[5]));
        let (results, _) = steam.query_all(&[10, 11], 2);
        assert_eq!(results.len(), 2);
        assert_eq!(*steam.fetched.borrow(), [CALL, CALL + 1]);
    }

    #[test]
    fn requests_never_exceed_the_limit() {
        // Nothing is answered, so only the first window is ever sent.
        for limit in [3, 8] {
            let mut steam = FakeSteam::new(vec![], Answer::apps(&[]));
            let ids: Vec<u64> = (0..100).collect();
            let (results, _) = steam.query_all(&ids, limit);
            assert_eq!(steam.requested.borrow().len(), limit);
            assert_eq!(results.len(), limit);
        }
    }

    #[test]
    fn a_missing_answer_does_not_hold_up_the_rest() {
        let frames = vec![vec![answer_to(1)], vec![answer_to(2)], vec![answer_to(3)]];
        let mut steam = FakeSteam::new(frames, Answer::apps(&[5]));
        let (results, end) = steam.query_all(&[10, 11, 12, 13], 2);
        assert_eq!(end, Ok(()));
        let order: Vec<u64> = results.iter().map(|(id, _)| *id).collect();
        assert_eq!(order, [11, 12, 13, 10]);
        assert_eq!(results[3].1, Err(QueryError::TimedOut));
    }

    #[test]
    fn stops_once_steam_no_longer_answers() {
        let ids: Vec<u64> = (0..1000).collect();
        let mut steam = FakeSteam::new(vec![vec![answer_to(0)]], Answer::apps(&[5]));
        let (results, end) = steam.query_all(&ids, 4);
        assert_eq!(end, Err(QueryError::Unresponsive));
        // One answer and four timeouts, during which the window was refilled.
        assert_eq!(results.len(), 5);
        assert_eq!(steam.requested.borrow().len(), 8);
    }

    #[test]
    fn the_receiver_can_stop_the_query() {
        let frames = vec![vec![answer_to(0), answer_to(1)]];
        let mut steam = FakeSteam::new(frames, Answer::apps(&[5]));
        let mut count = 0;
        let clock = ManualClock::default();
        let end = query(&mut steam, &clock, &[1, 2, 3], &options(2), |_| {
            count += 1;
            ControlFlow::Break(())
        });
        assert_eq!((count, end), (1, Ok(())));
        steam.assert_all_freed();
    }

    /// Any callback, biased towards ones that look like finished calls.
    fn any_callback() -> impl Strategy<Value = Queued> {
        let ids = prop_oneof![Just(COMPLETED_ID), any::<c_int>()];
        let raw = (ids, prop::collection::vec(any::<u8>(), 0..32));
        let call = (CALL - 1..CALL + 8, any::<bool>(), 0..RESULT_SIZE * 2).prop_map(
            |(call, right, size)| {
                if right {
                    completed(call, RESULT_ID, RESULT_SIZE)
                } else {
                    completed(call, RESULT_ID, size)
                }
            },
        );
        prop_oneof![raw, call]
    }

    proptest! {
        // Miri is far slower, and cannot save failing cases to a file.
        #![proptest_config(ProptestConfig {
            cases: if cfg!(miri) { 16 } else { 1024 },
            failure_persistence: None,
            ..ProptestConfig::default()
        })]

        /// Whatever Steam queues, every callback taken is freed once (checked
        /// by `FakeSteam::query_all`), no call is fetched twice, and each item
        /// has at most one result, or exactly one unless Steam went silent.
        #[test]
        fn any_callbacks_are_handled(
            frames in prop::collection::vec(prop::collection::vec(any_callback(), 0..6), 0..6),
            code in prop_oneof![Just(RESULT_OK), Just(REFUSALS[0]), any::<i32>()],
            count in any::<u32>(),
            items in 1..8u64,
            limit in 1..5usize,
        ) {
            let answer = Answer { code, count, ..Answer::apps(&[3; 32]) };
            let mut steam = FakeSteam::new(frames, answer);
            let ids: Vec<u64> = (0..items).collect();
            let (results, end) = steam.query_all(&ids, limit);
            let fetched = steam.fetched.borrow().len();
            let mut answered = 0;
            let mut by_id = BTreeMap::new();
            for (id, result) in results {
                match &result {
                    Ok(apps) => prop_assert_eq!(apps.len(), count.min(32) as usize),
                    Err(QueryError::Steam(error)) => prop_assert_eq!(*error, code),
                    Err(QueryError::TimedOut) => {}
                    Err(error) => prop_assert_eq!(*error, QueryError::UnexpectedResult),
                }
                answered += usize::from(result != Err(QueryError::TimedOut));
                prop_assert!(by_id.insert(id, result).is_none());
            }
            if REFUSALS.contains(&code) {
                prop_assert!(answered <= fetched);
            } else {
                prop_assert_eq!(answered, fetched);
            }
            match end {
                Ok(()) => prop_assert_eq!(by_id.len(), ids.len()),
                Err(QueryError::Refused) => prop_assert!(REFUSALS.contains(&code)),
                Err(error) => prop_assert_eq!(error, QueryError::Unresponsive),
            }
        }
    }
}

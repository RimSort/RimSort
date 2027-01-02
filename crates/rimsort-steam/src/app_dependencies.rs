//! `ISteamUGC::GetAppDependencies`, which the `steamworks` crate only exposes
//! as a raw binding.
//!
//! [`RawSteam`] is the boundary: its real implementation, [`LiveSteam`], only
//! forwards to Steam, and all handling of the memory Steam hands back is in
//! [`query`]. Miri cannot call Steam, so the tests run [`query`] against a
//! fake that allocates and frees memory the way Steam does.

#![allow(unsafe_code)]

use std::ffi::{c_int, c_void};
use std::fmt;
use std::marker::PhantomData;
use std::mem::{MaybeUninit, size_of};
use std::ptr::{NonNull, addr_of};
use std::time::Duration;

use steamworks::{Client, sys};

use rimsort_core::clock::Clock;

const COMPLETED_ID: c_int = sys::SteamAPICallCompleted_t_k_iCallback as c_int;
const COMPLETED_SIZE: usize = size_of::<sys::SteamAPICallCompleted_t>();
const RESULT_ID: c_int = sys::GetAppDependenciesResult_t_k_iCallback as c_int;
const RESULT_SIZE: usize = size_of::<sys::GetAppDependenciesResult_t>();
const RESULT_OK: i32 = sys::EResult::k_EResultOK as i32;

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

/// Ask the Steam client which apps a Workshop item requires.
pub(crate) fn query_steam(
    client: &Client,
    clock: &impl Clock,
    id: u64,
    timeout: Duration,
    poll_interval: Duration,
) -> Result<Vec<u32>, QueryError> {
    let mut steam = LiveSteam::new(client).ok_or(QueryError::NotSent)?;
    query(&mut steam, clock, id, timeout, poll_interval)
}

fn query<S: RawSteam>(
    steam: &mut S,
    clock: &impl Clock,
    id: u64,
    timeout: Duration,
    poll_interval: Duration,
) -> Result<Vec<u32>, QueryError> {
    let call = steam.request_app_dependencies(id);
    if call == sys::k_uAPICallInvalid {
        return Err(QueryError::NotSent);
    }
    let end = clock.now() + timeout;
    loop {
        steam.run_frame();
        while let Some(callback) = Callback::next(steam) {
            if let Some(completed) = callback.completed_call()
                && completed.m_hAsyncCall == call
            {
                return read_result(callback.steam, &completed);
            }
        }
        let now = clock.now();
        if now >= end {
            return Err(QueryError::TimedOut);
        }
        clock.sleep(poll_interval.min(end - now));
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
    use std::collections::VecDeque;

    use proptest::prelude::*;

    use super::*;
    use rimsort_core::clock::ManualClock;

    const CALL: sys::SteamAPICall_t = 42;
    const TIMEOUT: Duration = Duration::from_secs(10);
    const POLL_INTERVAL: Duration = Duration::from_millis(200);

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
        call: sys::SteamAPICall_t,
        /// Callbacks that each `run_frame` adds to the queue.
        frames: RefCell<VecDeque<Vec<Queued>>>,
        queue: RefCell<VecDeque<Queued>>,
        current: Cell<Option<*mut [u8]>>,
        taken: Cell<usize>,
        freed: Cell<usize>,
        answer: Answer,
        fetched: Cell<bool>,
    }

    impl FakeSteam {
        fn new(frames: Vec<Vec<Queued>>, answer: Answer) -> Self {
            Self {
                call: CALL,
                frames: RefCell::new(frames.into()),
                queue: RefCell::default(),
                current: Cell::new(None),
                taken: Cell::new(0),
                freed: Cell::new(0),
                answer,
                fetched: Cell::new(false),
            }
        }

        fn query(&mut self) -> Result<Vec<u32>, QueryError> {
            let result = query(self, &ManualClock::default(), 1, TIMEOUT, POLL_INTERVAL);
            assert_eq!(self.taken, self.freed, "every callback must be freed");
            assert!(self.current.get().is_none());
            result
        }
    }

    // SAFETY: `m_pubParam` points to a live allocation of `m_cubParam`
    // initialised bytes until it is freed, and `call_result` writes only
    // within `result`.
    unsafe impl RawSteam for FakeSteam {
        fn request_app_dependencies(&self, _id: u64) -> sys::SteamAPICall_t {
            self.call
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
            assert_eq!(call, CALL, "only our own call may be fetched");
            self.fetched.set(true);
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
            unsafe { code.write_unaligned(self.answer.code) };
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
        let result = query(&mut steam, &clock, 1, TIMEOUT, POLL_INTERVAL);
        assert_eq!(result, Err(QueryError::TimedOut));
        assert_eq!(clock.now(), TIMEOUT);
        assert!(!steam.fetched.get());
    }

    #[test]
    fn a_rejected_request_is_not_waited_for() {
        let mut steam = FakeSteam::new(vec![], Answer::apps(&[1]));
        steam.call = sys::k_uAPICallInvalid;
        assert_eq!(steam.query(), Err(QueryError::NotSent));
        assert_eq!(steam.taken.get(), 0);
    }

    /// Any callback, biased towards ones that look like finished calls.
    fn any_callback() -> impl Strategy<Value = Queued> {
        let ids = prop_oneof![Just(COMPLETED_ID), any::<c_int>()];
        let raw = (ids, prop::collection::vec(any::<u8>(), 0..32));
        let call = (CALL - 1..=CALL + 1, any::<bool>(), 0..RESULT_SIZE * 2).prop_map(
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
        /// by `FakeSteam::query`) and a result needs an answer to our call.
        #[test]
        fn any_callbacks_are_handled(
            frames in prop::collection::vec(prop::collection::vec(any_callback(), 0..6), 0..6),
            code in prop_oneof![Just(RESULT_OK), any::<i32>()],
            count in any::<u32>(),
        ) {
            let answer = Answer { code, count, ..Answer::apps(&[3; 32]) };
            let mut steam = FakeSteam::new(frames, answer);
            match steam.query() {
                Ok(apps) => {
                    prop_assert!(steam.fetched.get());
                    prop_assert_eq!(apps.len(), count.min(32) as usize);
                }
                Err(QueryError::Steam(error)) => prop_assert_eq!(error, code),
                Err(QueryError::TimedOut) => prop_assert!(!steam.fetched.get()),
                Err(error) => prop_assert_eq!(error, QueryError::UnexpectedResult),
            }
        }
    }
}

//! Time, replaceable in tests.

use std::time::{Duration, Instant};

/// A monotonic clock that can also wait.
pub trait Clock {
    /// Time elapsed since some fixed point.
    fn now(&self) -> Duration;
    /// Block for `duration`.
    fn sleep(&self, duration: Duration);
}

/// The real clock.
pub struct SystemClock(Instant);

impl SystemClock {
    /// A clock that starts now.
    #[allow(clippy::new_without_default)]
    pub fn new() -> Self {
        Self(Instant::now())
    }
}

impl Clock for SystemClock {
    fn now(&self) -> Duration {
        self.0.elapsed()
    }

    fn sleep(&self, duration: Duration) {
        std::thread::sleep(duration);
    }
}

/// A clock that only moves when something sleeps on it, for tests.
#[derive(Default)]
pub struct ManualClock(std::cell::Cell<Duration>);

impl Clock for ManualClock {
    fn now(&self) -> Duration {
        self.0.get()
    }

    fn sleep(&self, duration: Duration) {
        self.0.set(self.0.get() + duration);
    }
}

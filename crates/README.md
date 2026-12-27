# crates

The Rust side of RimSort: performance-sensitive internals that the Python app
imports as the `rimsort_native` package. Toolchain setup and the `just rust-*`
commands are in the
[development setup guide](../docs/development-guide/development-setup.md#rust-code).

## Layout

```text
crates/
├── pyproject.toml          # uv workspace member: maturin builds the package
├── python/rimsort_native/  # the Python package
│   ├── __init__.py
│   ├── _native.pyi         # hand-written stub for the compiled module
│   ├── <area>.py           # public re-exports, one per area
│   └── py.typed
├── rimsort-core/           # the logic, in plain Rust (no Python, no unsafe)
├── rimsort-steam/          # Steam client access, through steamworks-rs
│   └── redistributable_bin/  # Valve's Steamworks library, per platform
└── rimsort-native/         # thin PyO3 bindings, built as rimsort_native._native
```

The Cargo workspace itself is the repository root (`Cargo.toml`, `Cargo.lock`,
`rust-toolchain.toml`), and Cargo builds into `target/` there.

## Exposing a Rust function to Python

1. Write the function in a `rimsort-core` module, named after the `app/` area
   it replaces, with unit tests next to it. If it can fail, return a `Result`
   rather than logging: Rust code does not log.
2. Add a `#[pyfunction]` to `rimsort-native/src/<area>.rs`, and export it from
   the `_native` module in `lib.rs`. It only converts arguments, releases the GIL
   with `py.detach`, and calls the core; errors become Python exceptions
   (`io::Error` becomes `OSError`).
3. Declare it, with a docstring, in `python/rimsort_native/_native.pyi`,
   including the module's `__all__`. `tests/native/test_stubs.py` runs stubtest
   to check the stub against the built module.
4. Re-export it from `python/rimsort_native/<area>.py`, matching the core
   module (for example `rimsort_native.fs` for `rimsort_core::fs`).
5. Import it in `app/` from that submodule, never from `_native`, and delete
   the Python implementation it replaces: there is no fallback.
6. Run `uv sync` to rebuild the extension, then test the Python-facing
   behaviour through pytest under `tests/native/` or the caller's tests.

## The Steam crate

`rimsort-steam` is separate from `rimsort-core` because it links Valve's
`libsteam_api`, which nothing in the core should need in order to build or be
tested, and because it contains unsafe code.

It only connects RimSort to Steam. What to ask Steam for, in which order and how
to react is RimSort's behaviour and belongs in the core, which declares a trait
for the calls it needs. For example, `rimsort_core::subscriptions` has the steps
of a resubscribe and the `Workshop` trait, and `SteamClient` implements it.

The steps are a state machine (`subscriptions/machine.rs`), which never waits or
talks to Steam itself. That lets [stateright](https://www.stateright.rs) check them
for every order of events, including answers that never come and crashes at any point.

**The Steamworks library.** The files in `rimsort-steam/redistributable_bin/` come
from the same folder of **Steamworks SDK 1.64**, the version that
`steamworks-sys` 0.13.0 is generated from. When bumping `steamworks`, check the
SDK version in its README and replace all four files if it changed.

`rimsort-native`'s build script copies the one for the target platform to
`python/rimsort_native/`, beside the extension. It cannot stay in a subfolder
there: Valve's macOS library is built to be loaded from the same folder. If it
is missing or too old, importing `rimsort_native` fails.

**The unsafe code.** `steamworks` does not wrap `GetAppDependencies`, so
`app_dependencies.rs` calls it through the raw bindings. Miri cannot run Valve's
library, so that module is split: the `RawSteam` trait only forwards calls, and
everything that touches the memory Steam returns is generic over it. The tests
use a fake that allocates and frees like Steam does. `just rust-miri` runs them
for Linux (x86_64 and ARM), Windows and macOS, whose Steam structs are laid out differently. Keep
new logic out of the forwarding half, where Miri cannot see it.

## Why it is laid out this way

- **`pyproject.toml` sits above the crates.** uv only expands its rebuild
  `cache-keys` globs inside the member's own directory, so the member must
  contain every crate it builds.
- **The compiled module is private (`_native`).** PyO3 submodules cannot be
  imported with `from rimsort_native.fs import ...`; plain Python submodules
  can, and give each area a stable public name.
- **The version is `0.0.0+workspace`.** PyPI rejects local versions, so
  nothing published there can satisfy the root project's requirement, even if
  someone registers the `rimsort-native` name.
- **The stub is hand-written.** PyO3's generated stubs (`experimental-inspect`)
  are still experimental, and maturin 1.16 ignores its `generate-stubs`
  setting in `pyproject.toml`. stubtest keeps the hand-written stub honest
  until that changes.
- **`rust-version` is a real floor.** Nix builds with nixpkgs' `rustc`, not
  the pinned toolchain, so CI also builds with exactly the declared
  `rust-version`. Raise it when code needs a newer compiler.

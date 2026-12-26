"""Native (Rust) implementations of RimSort internals.

The compiled ``rimsort-native`` crate is the private ``_native`` module. Each
``rimsort-core`` area gets a public submodule here that re-exports its
functions, so callers import ``rimsort_native.<area>``, never ``_native``.
"""

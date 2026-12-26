//! Lets the extension find the Steamworks library that ships beside it.

fn main() {
    println!("cargo:rerun-if-changed=build.rs");
    // macOS and Windows already look next to the extension.
    if std::env::var("CARGO_CFG_TARGET_OS").as_deref() == Ok("linux") {
        println!("cargo:rustc-cdylib-link-arg=-Wl,-rpath,$ORIGIN");
    }
}

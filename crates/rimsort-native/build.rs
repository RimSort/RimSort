//! Puts the Steamworks library for the target beside the extension, which
//! loads it from there.

use std::path::Path;
use std::{env, fs};

fn main() {
    let os = env::var("CARGO_CFG_TARGET_OS").unwrap();
    let arch = env::var("CARGO_CFG_TARGET_ARCH").unwrap();
    let (folder, file) = match (os.as_str(), arch.as_str()) {
        ("linux", "x86_64") => ("linux64", "libsteam_api.so"),
        ("linux", "aarch64") => ("linuxarm64", "libsteam_api.so"),
        ("macos", _) => ("osx", "libsteam_api.dylib"),
        ("windows", "x86_64") => ("win64", "steam_api64.dll"),
        _ => panic!("there is no Steamworks library for {os} on {arch}"),
    };
    // macOS and Windows already look next to the extension.
    if os == "linux" {
        println!("cargo:rustc-cdylib-link-arg=-Wl,-rpath,$ORIGIN");
    }

    let crates = Path::new(env!("CARGO_MANIFEST_DIR")).parent().unwrap();
    let source = crates
        .join("rimsort-steam/redistributable_bin")
        .join(folder)
        .join(file);
    let destination = crates.join("python/rimsort_native").join(file);
    println!("cargo:rerun-if-changed=build.rs");
    println!("cargo:rerun-if-changed={}", source.display());
    println!("cargo:rerun-if-changed={}", destination.display());

    let library = fs::read(&source).unwrap();
    // A running RimSort may be using the file, so only replace it if it differs.
    if fs::read(&destination).ok().as_ref() != Some(&library) {
        fs::write(&destination, library).unwrap();
    }
}

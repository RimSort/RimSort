//! Filesystem operations.

use std::collections::HashSet;
use std::fs;
use std::path::{Path, PathBuf};

/// Whether a directory entry is a link that must not be traversed or counted.
///
/// On Windows every reparse point (symlinks, junctions, cloud placeholders, ...)
/// is skipped; on other platforms symlinks are skipped.
#[cfg(windows)]
fn is_link(metadata: &fs::Metadata) -> bool {
    use std::os::windows::fs::MetadataExt;
    const FILE_ATTRIBUTE_REPARSE_POINT: u32 = 0x400;
    metadata.file_attributes() & FILE_ATTRIBUTE_REPARSE_POINT != 0
}

#[cfg(not(windows))]
fn is_link(metadata: &fs::Metadata) -> bool {
    metadata.file_type().is_symlink()
}

/// Identity used to avoid visiting the same directory twice (e.g. bind mounts).
///
/// On Windows every reparse point is already skipped, so a directory cannot be
/// reached twice and no identity is needed.
#[cfg(unix)]
fn dir_identity(metadata: &fs::Metadata) -> Option<(u64, u64)> {
    use std::os::unix::fs::MetadataExt;
    Some((metadata.dev(), metadata.ino()))
}

#[cfg(not(unix))]
fn dir_identity(_metadata: &fs::Metadata) -> Option<(u64, u64)> {
    None
}

/// Total size in bytes of all regular files under `root`.
///
/// Links and junctions are neither followed nor counted. Unreadable
/// directories and entries are skipped, so a missing `root` measures 0.
pub fn dir_size(root: &Path) -> u64 {
    let mut total: u64 = 0;
    let mut visited = HashSet::new();
    if let Some(id) = fs::metadata(root).ok().as_ref().and_then(dir_identity) {
        visited.insert(id);
    }
    let mut stack: Vec<PathBuf> = vec![root.to_path_buf()];
    while let Some(current) = stack.pop() {
        let Ok(entries) = fs::read_dir(&current) else {
            continue;
        };
        for entry in entries.flatten() {
            // On Windows this comes from the directory listing (no extra syscall);
            // on Unix it is an lstat, so links are reported as links.
            let Ok(metadata) = entry.metadata() else {
                continue;
            };
            if is_link(&metadata) {
                continue;
            }
            if metadata.is_file() {
                total += metadata.len();
            } else if metadata.is_dir() {
                if let Some(id) = dir_identity(&metadata)
                    && !visited.insert(id)
                {
                    continue;
                }
                stack.push(entry.path());
            }
        }
    }
    total
}

#[cfg(test)]
mod tests {
    use super::dir_size;
    use std::fs;
    use std::path::Path;

    /// A directory link: a junction on Windows (no privileges needed), a
    /// symlink elsewhere.
    fn dir_link(target: &Path, link: &Path) {
        #[cfg(windows)]
        {
            let status = std::process::Command::new("cmd")
                .args(["/C", "mklink", "/J"])
                .arg(link)
                .arg(target)
                .output()
                .unwrap()
                .status;
            assert!(status.success(), "mklink /J failed");
        }
        #[cfg(unix)]
        std::os::unix::fs::symlink(target, link).unwrap();
    }

    #[test]
    fn empty_directory_is_zero() {
        let dir = tempfile::tempdir().unwrap();
        assert_eq!(dir_size(dir.path()), 0);
    }

    #[test]
    fn counts_nested_files() {
        let dir = tempfile::tempdir().unwrap();
        let deep = dir.path().join("a").join("b");
        fs::create_dir_all(&deep).unwrap();
        fs::write(dir.path().join("top.txt"), b"top").unwrap();
        fs::write(deep.join("deep.txt"), b"deep").unwrap();
        assert_eq!(dir_size(dir.path()), 7);
    }

    #[test]
    fn missing_directory_is_zero() {
        let dir = tempfile::tempdir().unwrap();
        assert_eq!(dir_size(&dir.path().join("missing")), 0);
    }

    #[test]
    fn linked_directories_are_not_followed() {
        let dir = tempfile::tempdir().unwrap();
        let outside = dir.path().join("outside");
        let module = dir.path().join("mod");
        fs::create_dir_all(&outside).unwrap();
        fs::create_dir_all(&module).unwrap();
        fs::write(outside.join("big.bin"), vec![0u8; 100]).unwrap();
        fs::write(module.join("own.txt"), b"own").unwrap();
        dir_link(&outside, &module.join("link"));
        dir_link(&module, &module.join("loop"));
        assert_eq!(dir_size(&module), 3);
    }
}

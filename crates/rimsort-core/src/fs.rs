//! Filesystem operations.

use std::collections::HashSet;
use std::fs;
use std::io::{self, Write};
use std::path::{Path, PathBuf};
use std::thread::sleep;
use std::time::Duration;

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

/// Return whether there are files under `root`, other than those with the extension
/// `ignore`. Links do not count, and neither does what cannot be read.
pub fn has_files(root: &Path, ignore: Option<&str>) -> bool {
    let entries = fs::read_dir(root).into_iter().flatten().flatten();
    entries.into_iter().any(|entry| {
        let path = entry.path();
        entry.file_type().is_ok_and(|kind| {
            kind.is_dir() && has_files(&path, ignore)
                || kind.is_file() && !has_extension(&path, ignore)
        })
    })
}

fn has_extension(path: &Path, extension: Option<&str>) -> bool {
    extension.is_some() && path.extension().and_then(|e| e.to_str()) == extension
}

/// Replace the file at `path`, or create it, so that it always has either its old or
/// its new content, even after a crash or power cut.
///
/// The new content is written to a temporary file next to it first.
pub fn write_atomically(path: &Path, content: &[u8]) -> io::Result<()> {
    let mut name = path.file_name().unwrap_or_default().to_owned();
    // Another process may be writing the same file.
    name.push(format!(".{}.tmp", std::process::id()));
    let new = path.with_file_name(name);
    let write = || {
        let mut file = fs::File::create(&new)?;
        file.write_all(content)?;
        // Otherwise, a power cut could leave an empty file at `path`.
        file.sync_all()?;
        drop(file);
        retry_while_locked(|| fs::rename(&new, path))
    };
    write().inspect_err(|_| {
        let _ = fs::remove_file(&new);
    })
}

/// Try again for up to 0.75 seconds while Windows refuses, as virus scanners and
/// search indexers lock files for a moment.
fn retry_while_locked(attempt: impl Fn() -> io::Result<()>) -> io::Result<()> {
    for delay in [50, 100, 200, 400] {
        match attempt() {
            Err(error) if is_locked(&error) => sleep(Duration::from_millis(delay)),
            result => return result,
        }
    }
    attempt()
}

fn is_locked(error: &io::Error) -> bool {
    const ERROR_ACCESS_DENIED: i32 = 5;
    const ERROR_SHARING_VIOLATION: i32 = 32;
    cfg!(windows)
        && matches!(
            error.raw_os_error(),
            Some(ERROR_ACCESS_DENIED | ERROR_SHARING_VIOLATION)
        )
}

/// Delete the files under `root` and the directories left empty, `root` included.
///
/// Files with the extension `keep` stay. Links are deleted without touching what
/// they point to, and `root` must not be one. Goes on after a failure and returns
/// the first one. A missing `root` is fine.
pub fn delete_files(root: &Path, keep: Option<&str>) -> io::Result<()> {
    match fs::symlink_metadata(root) {
        Err(error) if error.kind() == io::ErrorKind::NotFound => return Ok(()),
        Err(error) => return Err(at(root, &error)),
        Ok(metadata) if !metadata.is_dir() => {
            let error = io::Error::new(io::ErrorKind::NotADirectory, "not a directory");
            return Err(at(root, &error));
        }
        Ok(_) => {}
    }
    let mut result = Ok(());
    if clear(root, keep, &mut result) {
        let removed = fs::remove_dir(root).map_err(|error| at(root, &error));
        result = result.and(removed);
    }
    result
}

/// Delete the contents of `dir`, returning whether it is empty now. The first
/// failure is stored in `result`.
fn clear(dir: &Path, keep: Option<&str>, result: &mut io::Result<()>) -> bool {
    let entries = match fs::read_dir(dir).and_then(Iterator::collect::<io::Result<Vec<_>>>) {
        Ok(entries) => entries,
        Err(error) => {
            fail(result, dir, &error);
            return false;
        }
    };
    let mut empty = true;
    for entry in entries {
        let path = entry.path();
        // Neither symlinks nor junctions count as directories here.
        let is_dir = entry.file_type().is_ok_and(|kind| kind.is_dir());
        let stays = if is_dir {
            !clear(&path, keep, result)
        } else {
            has_extension(&path, keep)
        };
        if stays {
            empty = false;
        } else if let Err(error) = remove(&path, dir) {
            fail(result, &path, &error);
            empty = false;
        }
    }
    empty
}

/// Delete a file, link or empty directory in `parent`, even if it is read-only.
fn remove(path: &Path, parent: &Path) -> io::Result<()> {
    // Windows deletes links to directories like directories.
    let attempt = || fs::remove_file(path).or_else(|error| fs::remove_dir(path).map_err(|_| error));
    attempt().or_else(|error| {
        allow_removal(path, parent)?;
        attempt().map_err(|_| error)
    })
}

/// Windows refuses to delete what is read-only itself.
#[cfg(windows)]
fn allow_removal(path: &Path, _parent: &Path) -> io::Result<()> {
    let metadata = fs::symlink_metadata(path)?;
    if metadata.file_type().is_symlink() {
        // Would change what the link points to.
        return Ok(());
    }
    let mut permissions = metadata.permissions();
    #[allow(clippy::permissions_set_readonly_false)]
    permissions.set_readonly(false);
    fs::set_permissions(path, permissions)
}

/// Elsewhere, only the directory it is in matters.
#[cfg(unix)]
fn allow_removal(_path: &Path, parent: &Path) -> io::Result<()> {
    use std::os::unix::fs::PermissionsExt;
    let mut permissions = fs::metadata(parent)?.permissions();
    permissions.set_mode(permissions.mode() | 0o700);
    fs::set_permissions(parent, permissions)
}

fn fail(result: &mut io::Result<()>, path: &Path, error: &io::Error) {
    if result.is_ok() {
        *result = Err(at(path, error));
    }
}

/// Add the path to an error, which does not have it.
fn at(path: &Path, error: &io::Error) -> io::Error {
    io::Error::new(error.kind(), format!("{}: {error}", path.display()))
}

#[cfg(test)]
mod tests {
    use super::{delete_files, dir_size, has_files, write_atomically};
    use std::fs;
    use std::path::Path;

    /// A directory link: a junction on Windows (no privileges needed), a
    /// symlink elsewhere.
    pub(super) fn dir_link(target: &Path, link: &Path) {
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
    fn writing_atomically_replaces_the_file() {
        let dir = tempfile::tempdir().unwrap();
        let path = dir.path().join("file.txt");
        for content in ["old and longer", "new"] {
            write_atomically(&path, content.as_bytes()).unwrap();
            assert_eq!(fs::read_to_string(&path).unwrap(), content);
        }
        assert_eq!(fs::read_dir(dir.path()).unwrap().count(), 1);
    }

    #[test]
    fn failing_to_write_atomically_leaves_nothing_behind() {
        let dir = tempfile::tempdir().unwrap();
        let path = dir.path().join("directory");
        fs::create_dir(&path).unwrap();
        fs::write(path.join("file.txt"), "").unwrap();
        write_atomically(&path, b"new").unwrap_err();
        assert!(path.join("file.txt").exists());
        assert_eq!(fs::read_dir(dir.path()).unwrap().count(), 1);
    }

    #[cfg(windows)]
    #[test]
    fn writing_atomically_waits_for_short_locks() {
        use std::os::windows::fs::OpenOptionsExt;
        let dir = tempfile::tempdir().unwrap();
        let path = dir.path().join("file.txt");
        fs::write(&path, "old").unwrap();
        let mut exclusive = fs::OpenOptions::new();
        let lock = exclusive.read(true).share_mode(0).open(&path).unwrap();
        let unlock = std::thread::spawn(move || {
            std::thread::sleep(std::time::Duration::from_millis(100));
            drop(lock);
        });
        write_atomically(&path, b"new").unwrap();
        unlock.join().unwrap();
        assert_eq!(fs::read_to_string(&path).unwrap(), "new");
    }

    #[test]
    fn has_files_ignores_the_extension_and_empty_directories() {
        let dir = tempfile::tempdir().unwrap();
        let deep = dir.path().join("a").join("b");
        assert!(!has_files(&deep, None));
        fs::create_dir_all(&deep).unwrap();
        fs::write(deep.join("a.dds"), b"").unwrap();
        assert!(has_files(dir.path(), None));
        assert!(!has_files(dir.path(), Some("dds")));
        fs::write(deep.join("a.png"), b"").unwrap();
        assert!(has_files(dir.path(), Some("dds")));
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

    /// A mod folder with a texture and other files, some of them nested.
    fn mod_folder(parent: &Path) -> std::path::PathBuf {
        let root = parent.join("mod");
        fs::create_dir_all(root.join("Textures")).unwrap();
        fs::create_dir_all(root.join("About/Empty")).unwrap();
        for file in ["Textures/a.dds", "Textures/a.png", "About/About.xml", "dds"] {
            fs::write(root.join(file), b"x").unwrap();
        }
        root
    }

    #[test]
    fn deletes_everything() {
        let dir = tempfile::tempdir().unwrap();
        let root = mod_folder(dir.path());
        delete_files(&root, None).unwrap();
        assert!(!root.exists());
        assert!(dir.path().exists());
        delete_files(&root, None).expect("a missing directory is fine");
    }

    #[test]
    fn keeps_files_with_an_extension() {
        let dir = tempfile::tempdir().unwrap();
        let root = mod_folder(dir.path());
        delete_files(&root, Some("dds")).unwrap();
        assert!(root.join("Textures/a.dds").exists());
        assert_eq!(dir_size(&root), 1);
        assert_eq!(fs::read_dir(&root).unwrap().count(), 1);
    }

    #[test]
    fn deletes_links_but_not_what_they_point_to() {
        let dir = tempfile::tempdir().unwrap();
        let root = mod_folder(dir.path());
        let outside = dir.path().join("outside");
        fs::create_dir(&outside).unwrap();
        fs::write(outside.join("own.txt"), b"own").unwrap();
        dir_link(&outside, &root.join("link"));
        delete_files(&root, None).unwrap();
        assert!(!root.exists());

        dir_link(&outside, &root);
        delete_files(&root, None).unwrap_err();
        assert!(outside.join("own.txt").exists());
    }

    #[test]
    fn deletes_what_is_read_only() {
        let dir = tempfile::tempdir().unwrap();
        let root = mod_folder(dir.path());
        for path in ["About/About.xml", "About"] {
            let path = root.join(path);
            let mut permissions = fs::metadata(&path).unwrap().permissions();
            permissions.set_readonly(true);
            fs::set_permissions(path, permissions).unwrap();
        }
        delete_files(&root, None).unwrap();
        assert!(!root.exists());
    }

    #[cfg(windows)]
    #[test]
    fn goes_on_after_a_file_in_use() {
        use std::os::windows::fs::OpenOptionsExt;
        let dir = tempfile::tempdir().unwrap();
        let root = mod_folder(dir.path());
        let path = root.join("About/About.xml");
        let mut options = fs::OpenOptions::new();
        let in_use = options.read(true).share_mode(0).open(&path).unwrap();
        let error = delete_files(&root, None).unwrap_err();
        assert!(error.to_string().contains("About.xml"), "{error}");
        drop(in_use);
        assert_eq!(dir_size(&root), 1);
    }
}

/// Property tests of deleting files, on random folders.
#[cfg(test)]
mod properties {
    use std::collections::{BTreeMap, BTreeSet};

    use proptest::prelude::*;

    use super::tests::dir_link;
    use super::*;

    type Folder = BTreeMap<&'static str, Node>;

    #[derive(Debug, Clone)]
    enum Node {
        File {
            read_only: bool,
        },
        Folder {
            read_only: bool,
            content: Folder,
        },
        /// A link to a folder outside, or to the folder that everything is in.
        Link {
            outside: bool,
        },
    }

    fn folder(node: impl Strategy<Value = Node>) -> impl Strategy<Value = Folder> {
        let name = proptest::sample::select(vec![
            "About",
            "a.dds",
            "b.DDS",
            "c.png",
            "dds",
            ".dds",
            "d.dds.txt",
            "é 食.dds",
        ]);
        proptest::collection::btree_map(name, node, 0..5)
    }

    fn node() -> impl Strategy<Value = Node> {
        let leaf = prop_oneof![
            12 => proptest::bool::weighted(0.2).prop_map(|read_only| Node::File { read_only }),
            1 => any::<bool>().prop_map(|outside| Node::Link { outside }),
        ];
        leaf.prop_recursive(3, 24, 5, |node| {
            (proptest::bool::weighted(0.2), folder(node))
                .prop_map(|(read_only, content)| Node::Folder { read_only, content })
        })
    }

    fn create(path: &Path, content: &Folder, root: &Path, outside: &Path) {
        fs::create_dir(path).unwrap();
        for (name, node) in content {
            let path = path.join(name);
            let read_only = match node {
                Node::File { read_only } => {
                    fs::write(&path, b"x").unwrap();
                    *read_only
                }
                Node::Folder { read_only, content } => {
                    create(&path, content, root, outside);
                    *read_only
                }
                Node::Link { outside: true } => {
                    dir_link(outside, &path);
                    false
                }
                Node::Link { outside: false } => {
                    dir_link(root, &path);
                    false
                }
            };
            if read_only {
                let mut permissions = fs::metadata(&path).unwrap().permissions();
                permissions.set_readonly(true);
                fs::set_permissions(&path, permissions).unwrap();
            }
        }
    }

    /// Add the paths of what should be left of `content`, returning whether any is.
    fn expect(path: &Path, content: &Folder, keep: bool, left: &mut BTreeSet<PathBuf>) -> bool {
        let before = left.len();
        for (name, node) in content {
            let path = path.join(name);
            let stays = match node {
                Node::Folder { content, .. } => expect(&path, content, keep, left),
                // A name that is only ".dds" has no extension.
                _ => keep && name.ends_with(".dds") && *name != ".dds",
            };
            if stays {
                left.insert(path);
            }
        }
        left.len() > before
    }

    /// Add the paths of everything in `path`, without following links.
    fn list(path: &Path, found: &mut BTreeSet<PathBuf>) {
        for entry in fs::read_dir(path).unwrap().map(Result::unwrap) {
            found.insert(entry.path());
            if entry.file_type().unwrap().is_dir() {
                list(&entry.path(), found);
            }
        }
    }

    fn count_files(content: &Folder) -> u64 {
        let count = |node: &Node| match node {
            Node::File { .. } => 1,
            Node::Folder { content, .. } => count_files(content),
            Node::Link { .. } => 0,
        };
        content.values().map(count).sum()
    }

    proptest! {
        #![proptest_config(ProptestConfig {
            failure_persistence: None,
            ..ProptestConfig::with_cases(200)
        })]

        #[test]
        fn exactly_the_right_files_are_deleted(content in folder(node()), keep in any::<bool>()) {
            let dir = tempfile::tempdir().unwrap();
            let root = dir.path().join("mod");
            let outside = dir.path().join("outside");
            let other_file = outside.join("other.txt");
            fs::create_dir(&outside).unwrap();
            fs::write(&other_file, b"x").unwrap();
            create(&root, &content, &root, &outside);
            prop_assert_eq!(dir_size(&root), count_files(&content));

            let result = delete_files(&root, keep.then_some("dds"));

            prop_assert!(result.is_ok(), "{:?}", result);
            let mut expected = BTreeSet::from([outside.clone(), other_file.clone()]);
            if expect(&root, &content, keep, &mut expected) {
                expected.insert(root.clone());
            }
            let mut found = BTreeSet::new();
            list(dir.path(), &mut found);
            prop_assert_eq!(found, expected);

            // Also lets the temporary directory be deleted.
            delete_files(&root, None).unwrap();
            prop_assert!(!root.exists() && other_file.exists());
        }
    }
}

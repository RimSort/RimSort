//! A record of the items being resubscribed to, written before touching them.
//!
//! If Steam, RimSort or the computer stops partway, an item can be left without its
//! subscription or files, and Steam may still believe that it is installed. The
//! journal is how to find such items afterwards. Resubscribing again repairs them.

use std::collections::BTreeMap;
use std::fs;
use std::io;
use std::path::PathBuf;

use super::Cleanup;
use crate::fs::{has_files, write_atomically};

/// Marks an item in the file that was subscribed to again.
const SUBSCRIBED: &str = "subscribed";

/// The file that records which items are being resubscribed to.
///
/// It has a line for each item, and is missing if there are none.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Journal {
    path: PathBuf,
}

impl Journal {
    /// Use the file at `path`, whose directory must exist.
    pub fn new(path: impl Into<PathBuf>) -> Self {
        Self { path: path.into() }
    }

    /// Return the items to resubscribe to again, and forget the others.
    ///
    /// Those are the items that were not subscribed to again, and those that have
    /// no files other than the ones that `cleanup` keeps.
    pub fn unfinished(&self, cleanup: &Cleanup) -> io::Result<Vec<u64>> {
        let mut items = self.read()?;
        let before = items.len();
        items.retain(|&id, subscribed| {
            !*subscribed || !has_files(&cleanup.folder(id), cleanup.keep_extension.as_deref())
        });
        if items.len() != before {
            self.write(&items)?;
        }
        Ok(items.into_keys().collect())
    }

    /// Forget `ids`, whatever state they are in.
    pub fn forget(&self, ids: &[u64]) -> io::Result<()> {
        let mut items = self.read()?;
        let before = items.len();
        items.retain(|id, _| !ids.contains(id));
        if items.len() == before {
            return Ok(());
        }
        self.write(&items)
    }

    /// Record that an item is about to be unsubscribed from, returning whether it
    /// was unfinished already.
    pub(super) fn begin(&self, id: u64) -> io::Result<bool> {
        let mut items = self.read()?;
        let known = items.insert(id, false).is_some();
        self.write(&items)?;
        Ok(known)
    }

    /// Record that an item is subscribed to again.
    pub(super) fn subscribed(&self, id: u64) -> io::Result<()> {
        let mut items = self.read()?;
        items.insert(id, true);
        self.write(&items)
    }

    /// Return each item and whether it was subscribed to again.
    fn read(&self) -> io::Result<BTreeMap<u64, bool>> {
        let content = match fs::read(&self.path) {
            Err(error) if error.kind() == io::ErrorKind::NotFound => return Ok(BTreeMap::new()),
            content => content?,
        };
        // Skips damaged lines, rather than losing the other items as well.
        Ok(String::from_utf8_lossy(&content)
            .lines()
            .filter_map(|line| {
                let mut words = line.split_whitespace();
                let id = words.next()?.parse().ok()?;
                Some((id, words.next() == Some(SUBSCRIBED)))
            })
            .collect())
    }

    fn write(&self, items: &BTreeMap<u64, bool>) -> io::Result<()> {
        if items.is_empty() {
            return fs::remove_file(&self.path);
        }
        let lines: String = items
            .iter()
            .map(|(id, subscribed)| format!("{id} {}\n", if *subscribed { SUBSCRIBED } else { "" }))
            .collect();
        write_atomically(&self.path, lines.as_bytes())
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn journal(folder: &tempfile::TempDir) -> (Journal, Cleanup) {
        let cleanup = Cleanup {
            workshop_folder: folder.path().into(),
            keep_extension: Some("dds".into()),
        };
        (Journal::new(folder.path().join("journal.txt")), cleanup)
    }

    fn add_file(cleanup: &Cleanup, id: u64, name: &str) {
        fs::create_dir_all(cleanup.folder(id)).unwrap();
        fs::write(cleanup.folder(id).join(name), "").unwrap();
    }

    #[test]
    fn items_are_unfinished_until_subscribed_to_and_downloaded() {
        let folder = tempfile::tempdir().unwrap();
        let (journal, cleanup) = journal(&folder);
        assert!(journal.unfinished(&cleanup).unwrap().is_empty());

        assert!(!journal.begin(1).unwrap());
        add_file(&cleanup, 1, "About.xml");
        assert_eq!(journal.unfinished(&cleanup).unwrap(), [1]);
        assert!(journal.begin(1).unwrap());

        journal.subscribed(1).unwrap();
        fs::remove_file(cleanup.folder(1).join("About.xml")).unwrap();
        add_file(&cleanup, 1, "kept.dds");
        assert_eq!(journal.unfinished(&cleanup).unwrap(), [1]);

        add_file(&cleanup, 1, "About.xml");
        assert!(journal.unfinished(&cleanup).unwrap().is_empty());
        assert!(!journal.path.exists());
    }

    #[test]
    fn only_the_given_items_are_forgotten() {
        let folder = tempfile::tempdir().unwrap();
        let (journal, cleanup) = journal(&folder);
        journal.forget(&[1]).unwrap();
        for id in [3, 1, 2] {
            journal.begin(id).unwrap();
        }
        journal.forget(&[1, 4]).unwrap();
        assert_eq!(journal.unfinished(&cleanup).unwrap(), [2, 3]);
        journal.forget(&[2, 3]).unwrap();
        assert!(!journal.path.exists());
    }

    #[test]
    fn damaged_lines_are_skipped() {
        let folder = tempfile::tempdir().unwrap();
        let (journal, _) = journal(&folder);
        fs::write(&journal.path, b"1 subscribed\n\xff\0\n\n2 subscr\nx 3\n4").unwrap();
        let expected = BTreeMap::from([(1, true), (2, false), (4, false)]);
        assert_eq!(journal.read().unwrap(), expected);
    }
}

/// Property tests of the file, against a map in memory.
#[cfg(test)]
mod properties {
    use std::collections::BTreeSet;

    use proptest::collection::vec;
    use proptest::prelude::*;

    use super::*;

    #[derive(Debug, Clone)]
    enum Step {
        Begin(u64),
        Subscribed(u64),
        Forget(Vec<u64>),
        /// Files arrive or disappear.
        Files(u64, bool),
        Unfinished,
    }

    fn step() -> impl Strategy<Value = Step> {
        let id = 0..4u64;
        prop_oneof![
            3 => id.clone().prop_map(Step::Begin),
            2 => id.clone().prop_map(Step::Subscribed),
            1 => vec(id.clone(), 0..3).prop_map(Step::Forget),
            2 => (id, any::<bool>()).prop_map(|(id, exist)| Step::Files(id, exist)),
            2 => Just(Step::Unfinished),
        ]
    }

    proptest! {
        #![proptest_config(ProptestConfig { failure_persistence: None, ..ProptestConfig::with_cases(100) })]

        #[test]
        fn the_file_always_has_the_latest_state(steps in vec(step(), 1..20)) {
            let folder = tempfile::tempdir().unwrap();
            let cleanup = Cleanup {
                workshop_folder: folder.path().into(),
                keep_extension: None,
            };
            let mut items = BTreeMap::new();
            let mut with_files = BTreeSet::new();
            for step in steps {
                // As if RimSort had restarted in between.
                let journal = Journal::new(folder.path().join("journal"));
                match step {
                    Step::Begin(id) => {
                        prop_assert_eq!(journal.begin(id).unwrap(), items.insert(id, false).is_some());
                    }
                    Step::Subscribed(id) => {
                        journal.subscribed(id).unwrap();
                        items.insert(id, true);
                    }
                    Step::Forget(ids) => {
                        journal.forget(&ids).unwrap();
                        items.retain(|id, _| !ids.contains(id));
                    }
                    Step::Files(id, true) => {
                        fs::create_dir_all(cleanup.folder(id)).unwrap();
                        fs::write(cleanup.folder(id).join("About.xml"), "").unwrap();
                        with_files.insert(id);
                    }
                    Step::Files(id, false) => {
                        cleanup.delete(id).unwrap();
                        with_files.remove(&id);
                    }
                    Step::Unfinished => {
                        items.retain(|id, subscribed| !*subscribed || !with_files.contains(id));
                        let expected: Vec<u64> = items.keys().copied().collect();
                        prop_assert_eq!(journal.unfinished(&cleanup).unwrap(), expected);
                    }
                }
                prop_assert_eq!(journal.read().unwrap(), items.clone());
                prop_assert_eq!(journal.path.exists(), !items.is_empty());
            }
        }

        #[test]
        fn intact_lines_survive_damaged_ones(
            // Damaged lines are too short to be about the same items.
            lines in vec((vec(any::<u8>().prop_filter("ends the line", |b| *b != b'\n'), 0..9), any::<bool>()), 1..8),
        ) {
            let folder = tempfile::tempdir().unwrap();
            let journal = Journal::new(folder.path().join("journal"));
            let mut expected: BTreeMap<u64, bool> = BTreeMap::new();
            let mut content = Vec::new();
            for (id, (damaged, subscribed)) in (3_000_000_000..).zip(lines) {
                content.extend(damaged);
                content.extend(format!("\n{id} {}\n", if subscribed { SUBSCRIBED } else { "" }).bytes());
                expected.insert(id, subscribed);
            }
            fs::write(&journal.path, content).unwrap();
            // Writing the file again keeps them as well.
            journal.begin(1).unwrap();
            journal.forget(&[1]).unwrap();
            let mut items = journal.read().unwrap();
            items.retain(|id, _| *id >= 3_000_000_000);
            prop_assert_eq!(items, expected);
        }
    }
}

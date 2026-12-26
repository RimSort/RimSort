//! Mod ordering algorithms.

use std::collections::{BTreeSet, HashMap, HashSet, VecDeque};
use std::fmt;

/// A dependency graph: each item maps to the set of items it depends on.
///
/// Items that appear only as dependencies are items with no dependencies of
/// their own, and an item depending on itself is ignored.
pub type DependencyGraph = HashMap<String, HashSet<String>>;

/// The graph has a dependency cycle, so it has no topological order.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct CircularDependency {
    /// Items left unsorted: those in a cycle and those depending on one,
    /// in ascending order.
    pub unsorted: Vec<String>,
}

impl fmt::Display for CircularDependency {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(
            f,
            "circular dependencies leave {} items unsorted: {}",
            self.unsorted.len(),
            self.unsorted.join(", ")
        )
    }
}

impl std::error::Error for CircularDependency {}

/// The graph with items replaced by their index in ascending name order.
struct Indexed<'a> {
    names: Vec<&'a str>,
    /// Ascending dependency indices of each item, self-dependencies removed.
    deps: Vec<Vec<usize>>,
}

impl<'a> Indexed<'a> {
    fn new(graph: &'a DependencyGraph) -> Self {
        let names: Vec<&str> = graph
            .iter()
            .flat_map(|(item, deps)| std::iter::once(item).chain(deps))
            .map(String::as_str)
            .collect::<BTreeSet<_>>()
            .into_iter()
            .collect();
        let lookup: HashMap<&str, usize> = names.iter().enumerate().map(|(i, n)| (*n, i)).collect();
        let mut deps = vec![Vec::new(); names.len()];
        for (item, item_deps) in graph {
            let i = lookup[item.as_str()];
            let mut indices: Vec<usize> = item_deps
                .iter()
                .map(|dep| lookup[dep.as_str()])
                .filter(|&d| d != i)
                .collect();
            indices.sort_unstable();
            deps[i] = indices;
        }
        Self { names, deps }
    }

    fn owned(&self, indices: &[usize]) -> Vec<String> {
        indices.iter().map(|&i| self.names[i].to_owned()).collect()
    }
}

/// Group the graph's items into topological levels.
///
/// The first level holds the items with no dependencies; each later level holds
/// the items whose dependencies are all in earlier levels. Each level is in
/// ascending order. An empty graph has no levels.
pub fn topo_levels(graph: &DependencyGraph) -> Result<Vec<Vec<String>>, CircularDependency> {
    let indexed = Indexed::new(graph);
    let mut remaining: Vec<usize> = indexed.deps.iter().map(Vec::len).collect();
    let mut dependents = vec![Vec::new(); indexed.names.len()];
    for (item, deps) in indexed.deps.iter().enumerate() {
        for &dep in deps {
            dependents[dep].push(item);
        }
    }

    let mut levels = Vec::new();
    let mut level: Vec<usize> = (0..remaining.len())
        .filter(|&i| remaining[i] == 0)
        .collect();
    while !level.is_empty() {
        let mut next = Vec::new();
        for &item in &level {
            for &dependent in &dependents[item] {
                remaining[dependent] -= 1;
                if remaining[dependent] == 0 {
                    next.push(dependent);
                }
            }
        }
        next.sort_unstable();
        levels.push(indexed.owned(&level));
        level = next;
    }

    let unsorted: Vec<usize> = (0..remaining.len()).filter(|&i| remaining[i] > 0).collect();
    if unsorted.is_empty() {
        Ok(levels)
    } else {
        Err(CircularDependency {
            unsorted: indexed.owned(&unsorted),
        })
    }
}

/// Strongly connected components (Tarjan), without recursion.
fn strongly_connected_components(deps: &[Vec<usize>]) -> Vec<Vec<usize>> {
    const UNVISITED: usize = usize::MAX;
    let mut index = vec![UNVISITED; deps.len()];
    let mut low = vec![0; deps.len()];
    let mut on_stack = vec![false; deps.len()];
    let mut stack = Vec::new();
    let mut components = Vec::new();
    let mut next_index = 0;

    for root in 0..deps.len() {
        if index[root] != UNVISITED {
            continue;
        }
        index[root] = next_index;
        low[root] = next_index;
        next_index += 1;
        stack.push(root);
        on_stack[root] = true;
        // Each frame is an item and the position of the next edge to explore.
        let mut frames: Vec<(usize, usize)> = vec![(root, 0)];
        while let Some(frame) = frames.last_mut() {
            let item = frame.0;
            if let Some(&dep) = deps[item].get(frame.1) {
                frame.1 += 1;
                if index[dep] == UNVISITED {
                    index[dep] = next_index;
                    low[dep] = next_index;
                    next_index += 1;
                    stack.push(dep);
                    on_stack[dep] = true;
                    frames.push((dep, 0));
                } else if on_stack[dep] {
                    low[item] = low[item].min(index[dep]);
                }
                continue;
            }
            frames.pop();
            if let Some(&(parent, _)) = frames.last() {
                low[parent] = low[parent].min(low[item]);
            }
            if low[item] == index[item] {
                let mut component = Vec::new();
                while let Some(member) = stack.pop() {
                    on_stack[member] = false;
                    component.push(member);
                    if member == item {
                        break;
                    }
                }
                components.push(component);
            }
        }
    }
    components
}

/// A shortest cycle through `start` that stays inside `component`.
fn shortest_cycle(deps: &[Vec<usize>], component: &HashSet<usize>, start: usize) -> Vec<usize> {
    let mut parent: HashMap<usize, usize> = HashMap::new();
    let mut queue = VecDeque::from([start]);
    while let Some(item) = queue.pop_front() {
        for &dep in &deps[item] {
            if dep == start {
                let mut cycle = vec![item];
                while let Some(&previous) = parent.get(cycle.last().unwrap_or(&start)) {
                    cycle.push(previous);
                }
                cycle.reverse();
                return cycle;
            }
            if component.contains(&dep) && !parent.contains_key(&dep) {
                parent.insert(dep, item);
                queue.push_back(dep);
            }
        }
    }
    vec![start]
}

/// One dependency cycle per group of items that depend on each other.
///
/// Each cycle starts at the group's first item in ascending order and lists
/// items in dependency order, without repeating the first one; the last item
/// depends on the first. Cycles are in ascending order of their first item.
/// Breaking every cycle reported may still leave others in the same group.
pub fn find_cycles(graph: &DependencyGraph) -> Vec<Vec<String>> {
    let indexed = Indexed::new(graph);
    let mut cycles: Vec<Vec<usize>> = strongly_connected_components(&indexed.deps)
        .into_iter()
        .filter(|component| component.len() > 1)
        .map(|component| {
            let start = component.iter().copied().min().unwrap_or_default();
            let members: HashSet<usize> = component.into_iter().collect();
            shortest_cycle(&indexed.deps, &members, start)
        })
        .collect();
    cycles.sort_unstable();
    cycles.iter().map(|cycle| indexed.owned(cycle)).collect()
}

#[cfg(test)]
mod tests {
    use super::{CircularDependency, DependencyGraph, find_cycles, topo_levels};

    fn graph(edges: &[(&str, &[&str])]) -> DependencyGraph {
        edges
            .iter()
            .map(|(item, deps)| {
                (
                    (*item).to_owned(),
                    deps.iter().map(|d| (*d).to_owned()).collect(),
                )
            })
            .collect()
    }

    fn levels(levels: &[&[&str]]) -> Vec<Vec<String>> {
        levels
            .iter()
            .map(|level| level.iter().map(|s| (*s).to_owned()).collect())
            .collect()
    }

    #[test]
    fn empty_graph_has_no_levels() {
        assert_eq!(topo_levels(&graph(&[])), Ok(vec![]));
    }

    #[test]
    fn dependencies_come_first() {
        let g = graph(&[("a", &["b"]), ("b", &["c"]), ("c", &[])]);
        assert_eq!(topo_levels(&g), Ok(levels(&[&["c"], &["b"], &["a"]])));
    }

    #[test]
    fn item_lands_after_its_deepest_dependency() {
        let g = graph(&[
            ("top", &["left", "right"]),
            ("left", &["base"]),
            ("right", &[]),
        ]);
        assert_eq!(
            topo_levels(&g),
            Ok(levels(&[&["base", "right"], &["left"], &["top"]]))
        );
    }

    #[test]
    fn dependency_only_items_are_leaves() {
        let g = graph(&[("a", &["missing"])]);
        assert_eq!(topo_levels(&g), Ok(levels(&[&["missing"], &["a"]])));
    }

    #[test]
    fn self_dependency_is_ignored() {
        let g = graph(&[("a", &["a"]), ("b", &["a", "b"])]);
        assert_eq!(topo_levels(&g), Ok(levels(&[&["a"], &["b"]])));
        assert!(find_cycles(&g).is_empty());
    }

    #[test]
    fn cycle_is_an_error_naming_blocked_items() {
        let g = graph(&[("a", &["b"]), ("b", &["a"]), ("c", &["a"]), ("d", &[])]);
        assert_eq!(
            topo_levels(&g),
            Err(CircularDependency {
                unsorted: vec!["a".into(), "b".into(), "c".into()],
            })
        );
    }

    #[test]
    fn acyclic_graph_has_no_cycles() {
        let g = graph(&[("a", &["b", "c"]), ("b", &["c"]), ("c", &[])]);
        assert!(find_cycles(&g).is_empty());
    }

    #[test]
    fn finds_one_cycle_per_group() {
        let g = graph(&[
            ("a", &["b"]),
            ("b", &["c"]),
            ("c", &["a"]),
            ("x", &["y"]),
            ("y", &["x"]),
            ("z", &["a"]),
        ]);
        assert_eq!(find_cycles(&g), levels(&[&["a", "b", "c"], &["x", "y"]]));
    }

    #[test]
    fn reports_the_shortest_cycle_in_a_group() {
        let g = graph(&[
            ("a", &["b", "d"]),
            ("b", &["c"]),
            ("c", &["a"]),
            ("d", &["a"]),
        ]);
        assert_eq!(find_cycles(&g), levels(&[&["a", "d"]]));
    }

    #[test]
    fn dense_graph_does_not_enumerate_every_cycle() {
        // A complete graph on 40 items has astronomically many simple cycles.
        let names: Vec<String> = (0..40).map(|i| format!("m{i:02}")).collect();
        let g: DependencyGraph = names
            .iter()
            .map(|n| {
                (
                    n.clone(),
                    names.iter().filter(|d| *d != n).cloned().collect(),
                )
            })
            .collect();
        assert_eq!(find_cycles(&g), levels(&[&["m00", "m01"]]));
    }
}

/// Properties that pin down the levels exactly: an item's level is one more
/// than its deepest dependency's, which is what the `toposort` package returned.
#[cfg(test)]
mod properties {
    use super::{DependencyGraph, find_cycles, topo_levels};
    use proptest::prelude::*;
    use std::collections::{BTreeSet, HashMap, HashSet, VecDeque};

    /// Graphs of up to 40 items, with self-dependencies and items that appear
    /// only as dependencies. Half are acyclic, so both outcomes are covered.
    fn arb_graph() -> impl Strategy<Value = DependencyGraph> {
        (1usize..40)
            .prop_flat_map(|n| {
                (
                    proptest::collection::vec(proptest::bool::weighted(0.9), n),
                    proptest::collection::vec((0..n, 0..n), 0..n * 3),
                    any::<bool>(),
                )
            })
            .prop_map(|(is_key, edges, acyclic)| {
                let name = |i: usize| format!("m{i:02}");
                let mut graph: DependencyGraph = is_key
                    .iter()
                    .enumerate()
                    .filter(|(_, key)| **key)
                    .map(|(i, _)| (name(i), HashSet::new()))
                    .collect();
                for (item, dep) in edges {
                    if acyclic && item < dep {
                        continue;
                    }
                    if let Some(deps) = graph.get_mut(&name(item)) {
                        deps.insert(name(dep));
                    }
                }
                graph
            })
    }

    fn all_items(graph: &DependencyGraph) -> BTreeSet<&str> {
        graph
            .iter()
            .flat_map(|(item, deps)| std::iter::once(item).chain(deps))
            .map(String::as_str)
            .collect()
    }

    /// Dependencies of `item`, without itself.
    fn deps<'a>(graph: &'a DependencyGraph, item: &'a str) -> impl Iterator<Item = &'a str> {
        graph
            .get(item)
            .into_iter()
            .flatten()
            .map(String::as_str)
            .filter(move |dep| *dep != item)
    }

    /// Shortest number of edges from `from` to each item reachable through
    /// at least one edge.
    fn distances<'a>(graph: &'a DependencyGraph, from: &'a str) -> HashMap<&'a str, usize> {
        let mut distance = HashMap::new();
        let mut queue = VecDeque::from([(from, 0)]);
        while let Some((item, d)) = queue.pop_front() {
            for dep in deps(graph, item) {
                if !distance.contains_key(dep) {
                    distance.insert(dep, d + 1);
                    queue.push_back((dep, d + 1));
                }
            }
        }
        distance
    }

    proptest! {
        #![proptest_config(ProptestConfig::with_cases(2000))]

        #[test]
        fn levels_are_dependencies_first_and_as_early_as_possible(graph in arb_graph()) {
            let Ok(levels) = topo_levels(&graph) else {
                return Ok(());
            };
            let mut level_of = HashMap::new();
            for (i, level) in levels.iter().enumerate() {
                prop_assert!(!level.is_empty());
                prop_assert!(level.is_sorted());
                for item in level {
                    prop_assert!(level_of.insert(item.as_str(), i).is_none(), "{item} twice");
                }
            }
            prop_assert_eq!(level_of.keys().copied().collect::<BTreeSet<_>>(), all_items(&graph));
            for (&item, &level) in &level_of {
                let dep_levels: Vec<usize> = deps(&graph, item).map(|d| level_of[d]).collect();
                prop_assert!(dep_levels.iter().all(|&d| d < level));
                prop_assert_eq!(dep_levels.into_iter().max().map_or(0, |d| d + 1), level);
            }
        }

        #[test]
        fn unsorted_items_are_exactly_those_reaching_a_cycle(graph in arb_graph()) {
            let cycles = find_cycles(&graph);
            let cyclic: HashSet<&str> = cycles.iter().flatten().map(String::as_str).collect();
            let blocked: BTreeSet<&str> = all_items(&graph)
                .into_iter()
                .filter(|item| {
                    cyclic.contains(item) || distances(&graph, item).keys().any(|r| cyclic.contains(r))
                })
                .collect();
            match topo_levels(&graph) {
                Ok(_) => prop_assert!(cycles.is_empty()),
                Err(error) => {
                    prop_assert!(!cycles.is_empty());
                    let unsorted: Vec<&str> = error.unsorted.iter().map(String::as_str).collect();
                    prop_assert_eq!(unsorted, blocked.into_iter().collect::<Vec<_>>());
                }
            }
        }

        #[test]
        fn one_shortest_cycle_per_mutually_dependent_group(graph in arb_graph()) {
            let reach: HashMap<&str, HashMap<&str, usize>> = all_items(&graph)
                .into_iter()
                .map(|item| (item, distances(&graph, item)))
                .collect();
            // Each group of mutually dependent items, named by its first item.
            let groups: BTreeSet<&str> = reach
                .iter()
                .filter(|(item, r)| r.contains_key(*item))
                .map(|(item, r)| {
                    r.keys()
                        .copied()
                        .filter(|other| reach[other].contains_key(item))
                        .min()
                        .unwrap_or(item)
                })
                .collect();

            let cycles = find_cycles(&graph);
            prop_assert!(cycles.is_sorted());
            let starts: Vec<&str> = cycles.iter().map(|c| c[0].as_str()).collect();
            prop_assert_eq!(starts, groups.into_iter().collect::<Vec<_>>());
            for cycle in &cycles {
                let members: HashSet<&String> = cycle.iter().collect();
                prop_assert_eq!(members.len(), cycle.len());
                prop_assert!(cycle.len() >= 2);
                for (item, next) in cycle.iter().zip(cycle.iter().cycle().skip(1)) {
                    prop_assert!(graph[item].contains(next), "{item} -> {next} is not an edge");
                }
                let start = cycle[0].as_str();
                prop_assert_eq!(cycle.len(), reach[start][start]);
            }
        }
    }
}

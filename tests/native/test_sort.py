"""Tests for ``rimsort_native.sort``, the Python face of ``rimsort-core``'s sort module."""

import pytest
from rimsort_native.sort import CircularDependencyError, find_cycles, topo_levels


class TestTopoLevels:
    def test_empty_graph(self) -> None:
        assert topo_levels({}) == []

    def test_levels_are_dependencies_first_and_ascending(self) -> None:
        graph = {"c": {"a", "b"}, "b": {"a"}, "z": set(), "a": set()}
        assert topo_levels(graph) == [["a", "z"], ["b"], ["c"]]

    def test_dependency_only_items_are_included(self) -> None:
        assert topo_levels({"a": {"missing"}}) == [["missing"], ["a"]]

    def test_self_dependency_is_ignored(self) -> None:
        assert topo_levels({"a": {"a"}}) == [["a"]]

    def test_input_is_not_modified(self) -> None:
        graph = {"a": {"a", "b"}}
        topo_levels(graph)
        assert graph == {"a": {"a", "b"}}

    def test_cycle_raises(self) -> None:
        with pytest.raises(CircularDependencyError, match="a, b, c"):
            topo_levels({"a": {"b"}, "b": {"a"}, "c": {"a"}, "d": set()})

    def test_error_is_a_value_error(self) -> None:
        assert issubclass(CircularDependencyError, ValueError)


class TestFindCycles:
    def test_acyclic_graph(self) -> None:
        assert find_cycles({"a": {"b"}, "b": set()}) == []

    def test_one_cycle_per_group(self) -> None:
        graph = {
            "a": {"b"},
            "b": {"c"},
            "c": {"a"},
            "y": {"x"},
            "x": {"y"},
            "z": {"a"},
        }
        assert find_cycles(graph) == [["a", "b", "c"], ["x", "y"]]

    def test_self_dependency_is_not_a_cycle(self) -> None:
        assert find_cycles({"a": {"a"}}) == []

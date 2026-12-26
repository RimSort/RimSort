"""The Modern mods table reads each mod's C# flag off the GUI thread.

With the type filter on, a rebuild used to read the flag once per row,
and the first read of that flag lists the mod folder: about 3.6 seconds
on the main thread for an install of 1,749 mods, during which a close
waits. These tests build the real table over fake lists, with mods that
compute the flag the way the real model does (a cached property over the
Assemblies scan) and record every read with its thread.

A close must also end the table's folder-size walk at once instead of
waiting out its three-second limit, which the last test measures.
"""

from __future__ import annotations

import functools
import threading
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
from PySide6.QtCore import Qt, QThread
from PySide6.QtTest import QSignalSpy

from app.models.metadata.metadata_structure import ListedMod, ModType
from app.utils.files import subfolder_contains_candidate_path
from app.utils.generic import scanpath
from app.views.modern.modern_mod_type_scan import ModTypeScanWorker
from app.views.modern.modern_mods_table import (
    COL_NAME,
    ModernModsTable,
)

_CSHARP_TOOLTIP = "Contains custom C# assemblies (custom code)"
_XML_TOOLTIP = "Contains custom content (textures / XML)"
_TOOLTIPS_ROLE = Qt.ItemDataRole.UserRole + 3


class _RecordingMod:
    """A mod whose C# flag is computed the way ListedMod computes it: a
    cached property over the Assemblies scan. Every read is recorded with
    its thread, and ``delay`` slows each read down."""

    def __init__(
        self,
        uuid: str,
        mod_path: Path,
        reads: list[tuple[str, int]],
        *,
        delay: float = 0.0,
        mod_type: ModType = ModType.LOCAL,
    ) -> None:
        self.uuid = uuid
        self.name = f"Mod {uuid}"
        self.package_id = f"scan.{uuid}"
        self.mod_type = mod_type
        self.mod_version = "1.0.0"
        self.supported_versions = {"1.5"}
        self.authors = ["Author"]
        self.published_file_id = ""
        self.mod_path = mod_path
        self._reads = reads
        self._delay = delay

    @functools.cached_property
    def c_sharp_mod(self) -> bool:
        if self._delay:
            time.sleep(self._delay)
        self._reads.append((self.uuid, threading.get_ident()))
        return subfolder_contains_candidate_path(self.mod_path, "Assemblies", "*.dll")


def _make_mod_folder(root: Path, name: str, *, csharp: bool) -> Path:
    """A mod folder in the real on-disk shape: either with assemblies or
    with plain XML content."""
    folder = root / name
    if csharp:
        (folder / "Assemblies").mkdir(parents=True)
        (folder / "Assemblies" / f"{name}.dll").write_bytes(b"MZ")
    else:
        (folder / "Defs").mkdir(parents=True)
        (folder / "Defs" / "Things.xml").write_text("<Defs/>", encoding="utf-8")
    return folder


def _install(
    root: Path, csharp_mods: int, xml_mods: int, *, delay: float = 0.0
) -> tuple[dict[str, object], list[tuple[str, int]]]:
    """Lay out ``csharp_mods`` C# mods and ``xml_mods`` XML mods in
    ``root`` and return them with the read log."""
    reads: list[tuple[str, int]] = []
    mods: dict[str, object] = {}
    for index in range(csharp_mods):
        uuid = f"csharp_{index}"
        mods[uuid] = _RecordingMod(
            uuid, _make_mod_folder(root, uuid, csharp=True), reads, delay=delay
        )
    for index in range(xml_mods):
        uuid = f"xml_{index}"
        mods[uuid] = _RecordingMod(
            uuid, _make_mod_folder(root, uuid, csharp=False), reads, delay=delay
        )
    return mods, reads


def _scan_table(
    factory: Callable[..., ModernModsTable],
    root: Path,
    csharp_mods: int,
    xml_mods: int,
    **options: Any,
) -> tuple[ModernModsTable, list[tuple[str, int]]]:
    """A table over freshly laid-out mods with the type filter on, and
    the log of every flag read."""
    mods, reads = _install(root, csharp_mods, xml_mods, delay=options.pop("delay", 0.0))
    options.setdefault("mod_type_filter", True)
    options["active_columns"] = [
        "Default",
        "Folder Size" if options.pop("folder_size_column", False) else "Version",
        "PackageId",
    ]
    return factory(mods, settings=options), reads


def _row_tooltips(table: ModernModsTable, uuid: str) -> list[str]:
    row = table._uuid_rows[uuid]
    return list(row.data(COL_NAME, _TOOLTIPS_ROLE) or [])


def _assert_local_csharp_row(table: ModernModsTable) -> None:
    """A local C# mod's row carries its source tooltip and then the C#
    one."""
    assert _row_tooltips(table, "csharp_0") == [
        "Installed locally",
        _CSHARP_TOOLTIP,
    ]


def _wait_for_result(qtbot: Any, table: ModernModsTable) -> None:
    """Let the background pass finish and hand its result to the table."""
    worker = table._csharp_scan_worker
    spy = QSignalSpy(worker.result)
    qtbot.waitUntil(lambda: spy.count() > 0, timeout=10_000)
    flags = table._csharp_flags
    qtbot.waitUntil(lambda: bool(flags), timeout=2_000)


class TestRebuildReadsOffThread:
    def test_rebuild_never_reads_the_flag_on_the_gui_thread(
        self, modern_table_factory: Callable[..., ModernModsTable], tmp_path: Path
    ) -> None:
        table, reads = _scan_table(modern_table_factory, tmp_path, 3, 3)
        table.refresh()

        gui_thread = threading.get_ident()
        assert all(thread != gui_thread for _, thread in reads)

    def test_every_flag_is_read_on_one_background_thread(
        self,
        modern_table_factory: Callable[..., ModernModsTable],
        tmp_path: Path,
        qtbot: Any,
    ) -> None:
        table, reads = _scan_table(modern_table_factory, tmp_path, 3, 3)
        table.refresh()
        _wait_for_result(qtbot, table)

        threads = {thread for _, thread in reads}
        assert threads and threads != {threading.get_ident()}
        assert {uuid for uuid, _ in reads} == set(table._uuid_rows)

    def test_filter_off_reads_nothing_and_passes_nothing(
        self,
        modern_table_factory: Callable[..., ModernModsTable],
        tmp_path: Path,
        qtbot: Any,
    ) -> None:
        table, reads = _scan_table(
            modern_table_factory, tmp_path, 2, 2, mod_type_filter=False
        )
        spy = QSignalSpy(table._csharp_scan_worker.requested)
        qtbot.wait(200)

        assert reads == []
        assert spy.count() == 0
        for uuid in table._uuid_rows:
            tooltips = _row_tooltips(table, uuid)
            assert _CSHARP_TOOLTIP not in tooltips
            assert _XML_TOOLTIP not in tooltips


class TestIconsFollowTheRead:
    def test_rows_carry_no_type_tooltip_until_the_read_lands(
        self,
        modern_table_factory: Callable[..., ModernModsTable],
        tmp_path: Path,
        qtbot: Any,
    ) -> None:
        table, _ = _scan_table(modern_table_factory, tmp_path, 2, 2)
        for uuid in table._uuid_rows:
            assert _row_tooltips(table, uuid) == ["Installed locally"]

        _wait_for_result(qtbot, table)
        _assert_local_csharp_row(table)
        assert _row_tooltips(table, "xml_1") == ["Installed locally", _XML_TOOLTIP]

    def test_source_tooltip_keeps_its_place_before_the_type_one(
        self,
        modern_table_factory: Callable[..., ModernModsTable],
        tmp_path: Path,
        qtbot: Any,
    ) -> None:
        table, _ = _scan_table(modern_table_factory, tmp_path, 1, 0)
        mod = table.mods_panel.metadata_controller.get_mod("csharp_0")
        assert mod is not None
        mod.mod_type = ModType.STEAM_WORKSHOP

        table.refresh()
        _wait_for_result(qtbot, table)

        assert _row_tooltips(table, "csharp_0") == [
            "Subscribed via Steam",
            _CSHARP_TOOLTIP,
        ]

    @pytest.mark.parametrize("metadata_refreshed", [False, True])
    def test_only_a_metadata_refresh_asks_for_the_flags_again(
        self,
        modern_table_factory: Callable[..., ModernModsTable],
        tmp_path: Path,
        qtbot: Any,
        metadata_refreshed: bool,
    ) -> None:
        """A plain rebuild asks for nothing new; a metadata refresh asks
        for every flag again, since the folders may have changed."""
        table, _ = _scan_table(modern_table_factory, tmp_path, 2, 2)
        _wait_for_result(qtbot, table)
        spy = QSignalSpy(table._csharp_scan_worker.requested)

        if metadata_refreshed:
            table._on_metadata_refresh_starting()
        table.refresh()
        qtbot.wait(200)

        assert spy.count() == (1 if metadata_refreshed else 0)
        if metadata_refreshed:
            assert set(spy.at(0)[1]) == set(table._uuid_rows)
        else:
            _assert_local_csharp_row(table)


def _pick_mod_type(table: ModernModsTable, key: str) -> None:
    """Choose a mod type in the popup the way a click does: the real
    radio button, whose toggle re-applies the table's filter."""
    radios = table.filter_button.filter_panel._type_radios
    radios[key].setChecked(True)


class TestPopupTypeFilter:
    def test_unknown_flags_keep_their_rows_visible_then_the_read_hides(
        self,
        modern_table_factory: Callable[..., ModernModsTable],
        tmp_path: Path,
        qtbot: Any,
    ) -> None:
        table, _ = _scan_table(
            modern_table_factory, tmp_path, 2, 2, mod_type_filter=False
        )
        panel = table.filter_button.filter_panel
        try:
            _pick_mod_type(table, "csharp")
            # Nothing is known yet, so nothing is hidden
            assert all(not row.isHidden() for row in table._uuid_rows.values())

            _wait_for_result(qtbot, table)
            assert not table._uuid_rows["csharp_0"].isHidden()
            assert table._uuid_rows["xml_0"].isHidden()
        finally:
            panel.clear()

    def test_popup_filter_alone_asks_for_the_read(
        self,
        modern_table_factory: Callable[..., ModernModsTable],
        tmp_path: Path,
        qtbot: Any,
    ) -> None:
        table, reads = _scan_table(
            modern_table_factory, tmp_path, 1, 1, mod_type_filter=False
        )
        panel = table.filter_button.filter_panel
        try:
            assert reads == []

            _pick_mod_type(table, "xml")
            _wait_for_result(qtbot, table)

            assert {uuid for uuid, _ in reads} == {"csharp_0", "xml_0"}
            assert table._uuid_rows["csharp_0"].isHidden()
            assert not table._uuid_rows["xml_0"].isHidden()
        finally:
            panel.clear()


class TestCooperativeStop:
    def test_stop_ends_a_slow_pass_at_its_next_mod(
        self,
        modern_table_factory: Callable[..., ModernModsTable],
        tmp_path: Path,
        qtbot: Any,
    ) -> None:
        table, reads = _scan_table(modern_table_factory, tmp_path, 30, 0, delay=0.15)
        table.refresh()
        qtbot.waitUntil(lambda: bool(reads), timeout=5_000)

        started = time.perf_counter()
        table._stop_csharp_scan_thread()
        elapsed = time.perf_counter() - started

        # A full pass would take about 4.5 seconds
        assert elapsed < 1.5
        assert not table._csharp_scan_thread.isRunning()
        qtbot.wait(300)
        assert len(reads) <= 2
        assert table._csharp_flags == {}

    def test_worker_that_was_stopped_passes_nothing(self, qtbot: Any) -> None:
        thread = QThread()
        worker = ModTypeScanWorker()
        worker.moveToThread(thread)
        thread.start()
        results = QSignalSpy(worker.result)
        try:
            worker.stop()
            worker.requested.emit(
                1, {"a": _RecordingMod("a", Path("."), [], delay=0.0)}
            )

            qtbot.wait(300)
            assert results.count() == 0
        finally:
            worker.stop()
            thread.quit()
            assert thread.wait(3_000)


class TestCloseWhileFolderSizeWalks:
    def test_stop_ends_the_walk_without_the_full_three_second_wait(
        self,
        modern_table_factory: Callable[..., ModernModsTable],
        tmp_path: Path,
        qtbot: Any,
        mock_metadata_controller: Any,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        """A close while a mod folder is still being measured ends the
        walk at once; before the stop request this waited out the whole
        3,000 ms and then ended the process."""
        table, _ = _scan_table(
            modern_table_factory, tmp_path, 1, 0, folder_size_column=True
        )
        uuid = "csharp_0"
        mod = table.mods_panel.metadata_controller.get_mod(uuid)
        assert mod is not None and mod.mod_path is not None
        listed = ListedMod(name="Mod")
        listed.mod_path = Path(mod.mod_path)
        mock_metadata_controller.mods_metadata = {uuid: listed}
        worker = table._folder_size_worker
        reading = threading.Event()

        def slow_folder_read(current: str) -> Any:
            # Stands in for a folder that takes long to read: the read
            # holds until the worker is asked to stop
            reading.set()
            deadline = time.perf_counter() + 10
            while time.perf_counter() < deadline:
                if worker._stop_requested.is_set():
                    break
                time.sleep(0.005)
            return scanpath(current)

        monkeypatch.setattr("app.sort.mod_sorting.scanpath", slow_folder_read)
        # A metadata refresh queues every row's folder size again
        table._on_metadata_refresh_starting()
        table.refresh()
        assert reading.wait(5)

        started = time.perf_counter()
        table._stop_folder_size_thread()
        elapsed = time.perf_counter() - started

        assert elapsed < 1.5
        assert not table._folder_size_thread.isRunning()

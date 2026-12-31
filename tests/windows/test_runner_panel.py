import os
from pathlib import Path
from re import compile
from typing import Any
from unittest.mock import MagicMock, patch

import pytest
from PySide6.QtCore import QProcess

from app.utils.event_bus import EventBus
from app.windows.runner_panel import RunnerPanel


def _make_steamcmd_panel(tmp_path: Path, *, system: str = "Windows") -> Any:
    panel = RunnerPanel.__new__(RunnerPanel)
    panel.ansi_escape = compile(r"\x1B\[[0-?]*[ -/]*[@-~]")
    panel.system = system
    panel.previous_line = ""
    panel.steamcmd_current_pfid = ""
    panel.steamcmd_download_tracking = []
    panel.login_error = False
    panel.text = MagicMock()
    panel.progress_bar = MagicMock()
    panel.progress_bar.value.return_value = 0
    panel.process = MagicMock()
    panel.process.state.return_value = QProcess.ProcessState.Running
    panel.process.program.return_value = "C:/steamcmd/steamcmd.exe"
    panel._steamcmd_console_log_path = str(tmp_path / "console_log.txt")
    panel._steamcmd_log_timer = None
    panel._steamcmd_log_offset = 0
    panel._steamcmd_log_partial = ""
    panel._is_process_running = lambda name: name == "steamcmd"  # type: ignore[method-assign, assignment]
    panel._handle_steamcmd_output = lambda line: False  # type: ignore[method-assign]
    panel._handle_query_output = lambda line: False  # type: ignore[method-assign]
    return panel


def _make_pending_batch_panel(environment: dict[str, str] | None) -> Any:
    """Build a panel with just enough state to start the next SteamCMD batch."""
    panel = RunnerPanel.__new__(RunnerPanel)
    panel._pending_steamcmd_batches = [["12345"]]
    panel._steamcmd_batch_index = 1
    panel._steamcmd_wrapper = MagicMock()
    panel._steamcmd_wrapper._build_download_script.return_value = "/tmp/script.txt"
    panel._steamcmd_executable = "/steamcmd/steamcmd.sh"
    panel._steamcmd_environment = environment
    panel.message = MagicMock()  # type: ignore[method-assign]
    return panel


class TestRunnerPanelSteamcmdLogging:
    @patch("app.windows.runner_panel.logger")
    def test_steamcmd_lines_logged_at_info(self, mock_logger: MagicMock) -> None:
        panel = RunnerPanel.__new__(RunnerPanel)
        panel.process = MagicMock()
        panel.process.state.return_value = QProcess.ProcessState.Running
        panel.process.program.return_value = "/usr/bin/steamcmd"
        panel.text = MagicMock()
        panel.previous_line = ""
        panel.steamcmd_current_pfid = ""
        panel.steamcmd_download_tracking = []
        panel.login_error = False
        panel.progress_bar = MagicMock()
        panel.progress_bar.value.return_value = 0

        panel._is_process_running = lambda name: name == "steamcmd"  # type: ignore[method-assign, assignment]
        panel._handle_steamcmd_output = lambda line: False  # type: ignore[method-assign]
        panel._handle_query_output = lambda line: False  # type: ignore[method-assign]

        panel.message("  Downloading item 123...  ")

        mock_logger.info.assert_called_with("[SteamCMD] Downloading item 123...")


class TestRunnerPanelSteamcmdLogTail:
    def test_new_panel_has_no_process_environment_overrides(self, qapp: Any) -> None:
        panel = RunnerPanel()

        assert panel.process_last_environment is None
        assert panel._steamcmd_environment is None

    def test_poll_steamcmd_log_parses_new_lines(self, tmp_path: Path) -> None:
        log_path = tmp_path / "console_log.txt"
        log_path.write_text("Loading Steam API...ok\n", encoding="utf-8")

        panel = _make_steamcmd_panel(tmp_path)
        messages: list[str] = []
        panel.message = lambda line: messages.append(line)

        panel._poll_steamcmd_log()

        assert messages == ["Loading Steam API...ok"]

        log_path.write_text(
            "Loading Steam API...ok\nDownloading item 123...\n",
            encoding="utf-8",
        )
        panel._poll_steamcmd_log()

        assert messages == [
            "Loading Steam API...ok",
            "Downloading item 123...",
        ]

    def test_poll_steamcmd_log_partial_line_buffering(self, tmp_path: Path) -> None:
        log_path = tmp_path / "console_log.txt"
        log_path.write_bytes(b"Success. Downloaded item 12")

        panel = _make_steamcmd_panel(tmp_path)
        messages: list[str] = []
        panel.message = lambda line: messages.append(line)

        panel._poll_steamcmd_log()
        assert messages == []
        assert panel._steamcmd_log_partial == "Success. Downloaded item 12"

        with log_path.open("ab") as log_file:
            log_file.write(b"345\n")
        panel._poll_steamcmd_log()

        assert messages == ["Success. Downloaded item 12345"]
        assert panel._steamcmd_log_partial == ""

    def test_poll_steamcmd_log_final_flush(self, tmp_path: Path) -> None:
        log_path = tmp_path / "console_log.txt"
        log_path.write_bytes(b"partial line without newline")

        panel = _make_steamcmd_panel(tmp_path)
        messages: list[str] = []
        panel.message = lambda line: messages.append(line)

        panel._poll_steamcmd_log()
        assert messages == []

        panel._poll_steamcmd_log(final=True)
        assert messages == ["partial line without newline"]
        assert panel._steamcmd_log_partial == ""

    def test_poll_steamcmd_log_missing_file_noop(self, tmp_path: Path) -> None:
        panel = _make_steamcmd_panel(tmp_path)
        panel._steamcmd_console_log_path = str(tmp_path / "missing_log.txt")
        messages: list[str] = []
        panel.message = lambda line: messages.append(line)

        panel._poll_steamcmd_log()
        assert messages == []

    def test_poll_steamcmd_log_missing_file_final_flush_partial(
        self, tmp_path: Path
    ) -> None:
        panel = _make_steamcmd_panel(tmp_path)
        panel._steamcmd_console_log_path = str(tmp_path / "missing_log.txt")
        panel._steamcmd_log_partial = "leftover bytes"
        messages: list[str] = []
        panel.message = lambda line: messages.append(line)

        panel._poll_steamcmd_log(final=True)
        assert messages == ["leftover bytes"]
        assert panel._steamcmd_log_partial == ""

    def test_start_steamcmd_log_tail_empty_path_noop(self, tmp_path: Path) -> None:
        panel = _make_steamcmd_panel(tmp_path)
        panel._steamcmd_console_log_path = ""

        panel._start_steamcmd_log_tail()
        assert panel._steamcmd_log_timer is None

    @patch("app.windows.runner_panel.QTimer")
    def test_stop_steamcmd_log_tail_without_flush(
        self, mock_qtimer: MagicMock, tmp_path: Path
    ) -> None:
        mock_timer = MagicMock()
        mock_qtimer.return_value = mock_timer

        panel = _make_steamcmd_panel(tmp_path)
        messages: list[str] = []
        panel.message = lambda line: messages.append(line)

        panel._start_steamcmd_log_tail()
        panel._stop_steamcmd_log_tail(flush=False)

        mock_timer.stop.assert_called_once()
        assert panel._steamcmd_log_timer is None
        assert messages == []

    @patch("app.windows.runner_panel.QProcess")
    @patch("app.windows.runner_panel.QTimer")
    def test_steamcmd_log_timer_start_on_execute(
        self, mock_qtimer: MagicMock, mock_qprocess: MagicMock, tmp_path: Path
    ) -> None:
        mock_timer = MagicMock()
        mock_qtimer.return_value = mock_timer
        mock_process = MagicMock()
        mock_qprocess.return_value = mock_process

        panel = RunnerPanel.__new__(RunnerPanel)
        panel.system = "Windows"
        panel.todds_dry_run_support = False
        panel.process_last_command = ""
        panel.process_last_args = []
        panel.restart_process_button = MagicMock()
        panel.kill_process_button = MagicMock()
        panel.progress_bar = MagicMock()
        panel.message = MagicMock()  # type: ignore[method-assign]
        panel._steamcmd_console_log_path = str(tmp_path / "console_log.txt")
        panel._steamcmd_log_timer = None
        panel._steamcmd_log_offset = 0
        panel._steamcmd_log_partial = ""

        panel.execute("C:/steamcmd/steamcmd.exe", ['+runscript "script.txt"'], 3)

        mock_qtimer.assert_called_once()
        mock_timer.setInterval.assert_called_once_with(150)
        mock_timer.timeout.connect.assert_called_once()
        mock_timer.start.assert_called_once()
        mock_process.start.assert_called_once()

    @patch("app.windows.runner_panel.QProcess")
    def test_execute_applies_process_environment(
        self, mock_qprocess: MagicMock, tmp_path: Path
    ) -> None:
        mock_process = MagicMock()
        mock_qprocess.return_value = mock_process

        panel = _make_execute_panel(current_value=0, offset=0)

        steamcmd_home = tmp_path / "home"
        panel.execute(
            "/steamcmd/steamcmd.sh",
            ["+quit"],
            environment={"HOME": str(steamcmd_home)},
        )

        process_environment = mock_process.setProcessEnvironment.call_args.args[0]
        assert process_environment.value("HOME") == str(steamcmd_home)
        assert process_environment.value("PATH") == os.environ["PATH"]
        mock_process.start.assert_called_once()

    @patch("app.windows.runner_panel.QProcess")
    def test_next_steamcmd_batch_reuses_isolated_environment(
        self, mock_qprocess: MagicMock, tmp_path: Path
    ) -> None:
        mock_process = MagicMock()
        mock_qprocess.return_value = mock_process

        panel = _make_pending_batch_panel({"HOME": str(tmp_path / "home")})

        panel._start_next_steamcmd_batch()

        process_environment = mock_process.setProcessEnvironment.call_args.args[0]
        assert process_environment.value("HOME") == str(tmp_path / "home")
        mock_process.start.assert_called_once()

    @patch("app.windows.runner_panel.QProcess")
    def test_next_steamcmd_batch_applies_launch_prefix(
        self,
        mock_qprocess: MagicMock,
        nix_launch_prefix: str,
    ) -> None:
        """With RIMSORT_LAUNCH_PREFIX set (Nix steam-run FHS launcher), the
        follow-up batches must go through the prefix like the first batch."""
        mock_process = MagicMock()
        mock_qprocess.return_value = mock_process

        panel = _make_pending_batch_panel(None)

        panel._start_next_steamcmd_batch()

        mock_process.setProgram.assert_called_once_with(nix_launch_prefix)
        mock_process.setArguments.assert_called_once_with(
            ["/steamcmd/steamcmd.sh", '+runscript "/tmp/script.txt"']
        )
        mock_process.start.assert_called_once()

    @patch("app.windows.runner_panel.QProcess")
    def test_execute_starts_log_tail_for_wrapped_steamcmd(
        self, mock_qprocess: MagicMock, tmp_path: Path
    ) -> None:
        """SteamCMD behind a launcher (e.g. Nix steam-run) still gets the
        console log tail: the executable is an argument, not the program."""
        mock_qprocess.return_value = MagicMock()
        mock_timer = MagicMock()

        panel = _make_execute_panel(current_value=0, offset=0)
        panel._steamcmd_console_log_path = str(tmp_path / "console_log.txt")
        panel._steamcmd_log_timer = None
        panel._steamcmd_log_offset = 0
        panel._steamcmd_log_partial = ""

        with patch("app.windows.runner_panel.QTimer", return_value=mock_timer):
            panel.execute(
                "/nix/store/x-steam-run/bin/steam-run",
                ["/steamcmd/steamcmd.sh", '+runscript "script.txt"'],
                3,
            )

        mock_timer.start.assert_called_once()

    @pytest.mark.parametrize(
        ("program", "args", "is_steamcmd"),
        [
            pytest.param("/usr/bin/steamcmd", ["+quit"], True, id="program"),
            # A wrapper (e.g. Nix steam-run) receives the real executable
            # as an argument.
            pytest.param(
                "/nix/store/x-steam-run/bin/steam-run",
                ["/steamcmd/steamcmd.sh", '+runscript "script.txt"'],
                True,
                id="wrapped-executable",
            ),
            # todds optimizing the SteamCMD workshop folder is not SteamCMD.
            pytest.param(
                "/opt/RimSort/todds/todds",
                ["-p", "/data/steamcmd/steamapps/workshop/content/294100"],
                False,
                id="data-path-argument",
            ),
        ],
    )
    def test_is_process_running_identifies_steamcmd(
        self, program: str, args: list[str], is_steamcmd: bool
    ) -> None:
        panel = RunnerPanel.__new__(RunnerPanel)
        panel.process = MagicMock()
        panel.process.state.return_value = QProcess.ProcessState.Running
        panel.process.program.return_value = program
        panel.process.arguments.return_value = args

        assert panel._is_process_running("steamcmd") is is_steamcmd
        assert panel._is_process_running("todds") is not is_steamcmd

    def test_restart_reuses_process_environment(self, tmp_path: Path) -> None:
        panel = RunnerPanel.__new__(RunnerPanel)
        panel.process_last_command = "/steamcmd/steamcmd.sh"
        panel.process_last_args = ["+quit"]
        panel.process_last_environment = {"HOME": str(tmp_path / "home")}
        panel.message = MagicMock()  # type: ignore[method-assign]
        panel.execute = MagicMock()  # type: ignore[method-assign]

        panel._do_restart_process()

        panel.execute.assert_called_once_with(
            "/steamcmd/steamcmd.sh",
            ["+quit"],
            environment={"HOME": str(tmp_path / "home")},
        )

    @patch("app.windows.runner_panel.QTimer")
    def test_steamcmd_log_timer_stop_on_finished(
        self, mock_qtimer: MagicMock, tmp_path: Path
    ) -> None:
        mock_timer = MagicMock()
        mock_qtimer.return_value = mock_timer

        panel = _make_steamcmd_panel(tmp_path)
        panel.todds_dry_run_support = False
        panel.process_killed = False
        panel.redownloading = False
        panel._pending_steamcmd_batches = []
        panel.windowTitle = MagicMock(return_value="SteamCMD Downloader")
        panel._handle_steamcmd_completion = MagicMock()
        panel.process_complete = MagicMock()
        panel.message = MagicMock()
        panel.process.terminate = MagicMock()

        panel._start_steamcmd_log_tail()
        assert panel._steamcmd_log_timer is mock_timer

        panel.finished()

        mock_timer.stop.assert_called_once()
        mock_timer.deleteLater.assert_called_once()
        assert panel._steamcmd_log_timer is None
        panel._handle_steamcmd_completion.assert_called_once()

    @patch("app.windows.runner_panel.QTimer")
    def test_steamcmd_log_timer_stop_on_kill(
        self, mock_qtimer: MagicMock, tmp_path: Path
    ) -> None:
        mock_timer = MagicMock()
        mock_qtimer.return_value = mock_timer

        panel = _make_steamcmd_panel(tmp_path)
        panel.process_killed = False
        panel.process.state.return_value = QProcess.ProcessState.Running
        panel.process.processId.return_value = 1234
        panel.process.waitForFinished.return_value = True

        panel._start_steamcmd_log_tail()
        assert panel._steamcmd_log_timer is mock_timer

        with patch("app.windows.runner_panel.psutil.Process") as mock_psutil:
            mock_parent = MagicMock()
            mock_parent.children.return_value = []
            mock_psutil.return_value = mock_parent
            panel._do_kill_process()

        mock_timer.stop.assert_called_once()
        mock_timer.deleteLater.assert_called_once()
        assert panel._steamcmd_log_timer is None

    def test_handle_output_bypasses_pipe_on_windows_for_steamcmd(
        self, tmp_path: Path
    ) -> None:
        panel = _make_steamcmd_panel(tmp_path, system="Windows")
        panel.process.readAll = MagicMock()
        panel.message = MagicMock()

        panel.handle_output()

        panel.process.readAll.assert_not_called()
        panel.message.assert_not_called()

    def test_handle_output_uses_pipe_on_linux_for_steamcmd(
        self, tmp_path: Path
    ) -> None:
        panel = _make_steamcmd_panel(tmp_path, system="Linux")
        panel.process.readAll.return_value = MagicMock(
            data=MagicMock(return_value=b"line one\nline two\n")
        )
        messages: list[str] = []
        panel.message = lambda line: messages.append(line)

        panel.handle_output()

        assert messages == ["line one", "line two"]

    def test_handle_output_replaces_undecodable_bytes(self, tmp_path: Path) -> None:
        panel = _make_steamcmd_panel(tmp_path)
        panel._is_process_running = lambda name: name == "todds"
        messages: list[str] = []
        panel.message = lambda line: messages.append(line)
        panel.process.readAll.return_value.data.return_value = (
            b"first line\nC:/Mods/\xa8/a.png\nProgress: 1/2"
        )

        panel.handle_output()

        assert messages == ["first line\nC:/Mods/\ufffd/a.png\nProgress: 1/2"]


def _make_panel_with_real_output_handler(tmp_path: Path) -> Any:
    panel = _make_steamcmd_panel(tmp_path)
    del panel._handle_steamcmd_output  # use the real method, not the stub
    panel.steamcmd_current_pfid = "123"
    panel.steamcmd_download_tracking = ["123"]
    return panel


class TestSteamcmdDownloadSucceededSignal:
    """Covers the per-mod success signal that backs preserving the Mod
    Downloader's wait-list: successful mods should be droppable from it,
    failed ones should not.
    """

    def test_success_line_emits_signal_and_clears_tracking(
        self, tmp_path: Path, fresh_event_bus: None
    ) -> None:
        panel = _make_panel_with_real_output_handler(tmp_path)
        received: list[str] = []
        EventBus().steamcmd_mod_download_succeeded.connect(received.append)

        panel._handle_steamcmd_output(
            'Success. Downloaded item 123 to "C:/mods/123" (1234 bytes)'
        )

        assert received == ["123"]
        assert panel.steamcmd_download_tracking == []

    def test_error_line_does_not_emit_signal(
        self, tmp_path: Path, fresh_event_bus: None
    ) -> None:
        panel = _make_panel_with_real_output_handler(tmp_path)
        received: list[str] = []
        EventBus().steamcmd_mod_download_succeeded.connect(received.append)

        panel._handle_steamcmd_output("ERROR! Download item 123 failed (Timeout).")

        assert received == []
        assert panel.steamcmd_download_tracking == ["123"]


def _make_progress_panel() -> Any:
    panel = RunnerPanel.__new__(RunnerPanel)
    panel.progress_bar = MagicMock()
    panel.progress_bar.value.return_value = 0
    panel._progress_offset = 0
    return panel


def _make_execute_panel(current_value: int, offset: int) -> Any:
    """Build a panel with just enough state for RunnerPanel.execute()."""
    panel = RunnerPanel.__new__(RunnerPanel)
    panel.system = "Linux"
    panel.todds_dry_run_support = False
    panel.process_last_command = ""
    panel.process_last_args = []
    panel.restart_process_button = MagicMock()
    panel.kill_process_button = MagicMock()
    panel.progress_bar = MagicMock()
    panel.progress_bar.value.return_value = current_value
    panel.message = MagicMock()  # type: ignore[method-assign]
    panel._steamcmd_console_log_path = ""
    panel._progress_offset = offset
    return panel


class TestProgressOffset:
    """The bar must only ever move forward across sequential phases."""

    def test_fresh_panel_starts_at_zero(self, qapp: Any) -> None:
        assert RunnerPanel()._progress_offset == 0

    def test_todds_output_applies_offset(self) -> None:
        panel = _make_progress_panel()
        panel._progress_offset = 100

        assert panel._handle_todds_output("Progress: 5/20") is True

        panel.progress_bar.setRange.assert_called_once_with(100, 120)
        panel.progress_bar.setValue.assert_called_once_with(105)

    def test_query_output_applies_offset(self) -> None:
        panel = _make_progress_panel()
        panel._progress_offset = 40

        consumed = panel._handle_query_output(
            "IPublishedFileService/QueryFiles page [10/50]"
        )

        assert consumed is True
        panel.progress_bar.setRange.assert_called_once_with(40, 90)
        panel.progress_bar.setValue.assert_called_once_with(50)

    @patch("app.windows.runner_panel.QProcess")
    def test_execute_carries_previous_progress_forward(
        self, mock_qprocess: MagicMock
    ) -> None:
        mock_qprocess.return_value = MagicMock()
        panel = _make_execute_panel(current_value=30, offset=0)

        panel.execute("/steamcmd/steamcmd.sh", ['+runscript "s.txt"'], 10)

        assert panel._progress_offset == 30
        panel.progress_bar.setRange.assert_called_once_with(0, 40)
        panel.progress_bar.setValue.assert_called_with(30)

    @patch("app.windows.runner_panel.QProcess")
    def test_execute_without_total_keeps_offset_and_range(
        self, mock_qprocess: MagicMock
    ) -> None:
        mock_qprocess.return_value = MagicMock()
        panel = _make_execute_panel(current_value=0, offset=55)

        panel.execute("/todds/todds", ["-p", "list.txt"], -1)

        panel.progress_bar.setRange.assert_not_called()
        panel.progress_bar.setValue.assert_called_once_with(55)

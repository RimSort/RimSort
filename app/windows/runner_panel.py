import os
from concurrent.futures import Future, ThreadPoolExecutor
from pathlib import Path
from time import monotonic
from collections.abc import Mapping, Sequence
from platform import system
from re import compile, search
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from app.utils.steam.steamcmd.wrapper import SteamcmdInterface

import psutil
from loguru import logger
from PySide6.QtCore import QProcess, QProcessEnvironment, Qt, QTimer, Signal
from PySide6.QtGui import QCloseEvent, QFont, QIcon, QKeyEvent, QTextCursor
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPlainTextEdit,
    QProgressBar,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from app.utils.app_info import AppInfo
from app.utils.event_bus import EventBus
from app.utils.generic import apply_launch_prefix
from app.utils.steam.webapi.wrapper import (
    ISteamRemoteStorage_GetPublishedFileDetails,
)
from app.views.dialogue import (
    BinaryChoiceDialog,
    show_dialogue_conditional,
    show_dialogue_file,
    show_warning,
)


def matches_wrapped_program(
    program_name: str, program: str, args: Sequence[str]
) -> bool:
    """Match a process by its program, or by the wrapped executable.

    The program may be a launcher wrapper (e.g. the Nix steam-run FHS
    launcher via RIMSORT_LAUNCH_PREFIX) that receives the real executable
    as one of its arguments instead of running it directly. Arguments match
    by file name only: data paths such as todds targets inside the SteamCMD
    workshop folder must not identify the process as SteamCMD.
    """
    if program_name in program:
        return True
    return any(
        program_name in arg.replace("\\", "/").rsplit("/", 1)[-1] for arg in args
    )


class RunnerPanel(QWidget):
    """
    A generic, read-only panel that can be used to display output from something.
    It also has a built-in QProcess functionality.
    """

    closing_signal = Signal()

    def __init__(
        self,
        todds_dry_run_support: bool = False,
        steamcmd_download_tracking: list[str] | None = None,
        steam_db: dict[str, Any] | None = None,
        auto_close_on_complete: bool = False,
    ):
        """
        Initialize the RunnerPanel widget.

        Args:
            todds_dry_run_support: Whether to support TODDS dry run mode
            steamcmd_download_tracking: List of Steam Workshop IDs to track
            steam_db: Dictionary of Steam mod information
            auto_close_on_complete: If True, automatically close window after process completes
        """
        super().__init__()
        logger.debug("Initializing RunnerPanel")

        # Initialize instance variables
        self.ansi_escape = compile(r"\x1B\[[0-?]*[ -/]*[@-~]")
        self.system = system()
        self.installEventFilter(self)
        self.previous_line = ""
        self.steamcmd_download_tracking = steamcmd_download_tracking or []
        # RIMSORT_STEAMCMD_BATCH_PROGRESS: freeze the requested IDs for the
        # denominator; the mutable tracking list shrinks as downloads succeed.
        self._steamcmd_batch_pfids = list(dict.fromkeys(self.steamcmd_download_tracking))
        self.steam_db = steam_db or {}
        self.todds_dry_run_support = todds_dry_run_support
        self.auto_close_on_complete = auto_close_on_complete

        # Process-related variables
        self.process = QProcess()
        self.process_killed = False
        self.process_last_output = ""
        self.process_last_command = ""
        self.process_last_args: Sequence[str] = []
        self.process_last_environment: dict[str, str] | None = None
        self.steamcmd_current_pfid: str | None = None
        self.login_error = False
        self.redownloading = False

        # Batch-download state (populated by SteamcmdInterface.download_mods)
        self._pending_steamcmd_batches: list[list[str]] = []
        self._steamcmd_executable: str = ""
        self._steamcmd_wrapper: SteamcmdInterface | None = None
        self._steamcmd_environment: dict[str, str] | None = None
        self._steamcmd_batch_index: int = 1  # 1-based; first batch already sent

        # SteamCMD console_log.txt tail (live logs on Windows)
        self._steamcmd_log_timer: QTimer | None = None
        self._steamcmd_log_offset: int = 0
        self._steamcmd_log_partial: str = ""
        self._steamcmd_console_log_path: str = ""
        # RIMSORT_LIVE_STEAMCMD_PROGRESS: live per-item SteamCMD byte tracking.
        self._steamcmd_item_progress_timer = QTimer(self)
        self._steamcmd_item_progress_timer.setInterval(1000)
        self._steamcmd_item_progress_timer.timeout.connect(
            self._poll_steamcmd_item_progress
        )
        self._steamcmd_item_size_executor = ThreadPoolExecutor(
            max_workers=2, thread_name_prefix="rimsort-workshop-size"
        )
        self._steamcmd_batch_size_future: Future[tuple[list[Any], list[str], list[str]]] | None = None
        self._steamcmd_item_size_future: Future[tuple[list[Any], list[str], list[str]]] | None = None
        self._steamcmd_item_pfid: str | None = None
        self._steamcmd_item_expected_bytes = 0
        self._steamcmd_item_last_bytes = 0
        self._steamcmd_item_last_sample = monotonic()
        self._steamcmd_item_speed = 0.0
        self._steamcmd_item_title = ""

        # RIMSORT_STEAMCMD_BATCH_PROGRESS: batch-wide size and transfer accounting.
        self._steamcmd_batch_expected_by_pfid: dict[str, int] = {}
        self._steamcmd_batch_expected_bytes = 0
        self._steamcmd_batch_completed_bytes: dict[str, int] = {}
        self._steamcmd_batch_transferred_bytes = 0
        self._steamcmd_batch_last_sampled_bytes = 0
        self._steamcmd_batch_last_sample = monotonic()
        self._steamcmd_batch_speed = 0.0
        self._steamcmd_batch_size_lookup_done = not bool(self._steamcmd_batch_pfids)
        if self._steamcmd_batch_pfids:
            self._steamcmd_batch_size_future = self._steamcmd_item_size_executor.submit(
                ISteamRemoteStorage_GetPublishedFileDetails,
                list(self._steamcmd_batch_pfids),
            )
        # forward instead of restarting at 0 for each one
        self._progress_offset: int = 0

        # Set up UI components
        self._setup_text_display()
        self._setup_buttons()
        self._setup_progress_bar()
        self._setup_layouts()

        # Clear the display
        self._do_clear_runner()

        # Set the window size
        self.resize(900, 600)

    def _setup_text_display(self) -> None:
        """Set up the text display area."""
        self.text = QPlainTextEdit()
        self.text.verticalScrollBar().setValue(self.text.verticalScrollBar().maximum())
        self.text.setReadOnly(True)
        self.text.setObjectName("RunnerPanelText")

        # Set font based on platform
        font_mapping = {
            "Darwin": "Monaco",
            "Linux": "DejaVu Sans Mono",
            "Windows": "Cascadia Code",
        }
        font_name = font_mapping.get(self.system)
        if font_name:
            self.text.setFont(QFont(font_name))

    def _setup_buttons(self) -> None:
        """Set up the control buttons."""
        # Set object name for styling
        self.setObjectName("RunnerPanel")

        # Clear button
        self.clear_runner_icon = QIcon(
            str(AppInfo().theme_data_folder / "default-icons" / "clear.png")
        )
        self.clear_runner_button = QToolButton()
        self.clear_runner_button.setIcon(self.clear_runner_icon)
        self.clear_runner_button.clicked.connect(self._do_clear_runner)
        self.clear_runner_button.setToolTip(
            self.tr("Clear the text currently displayed by the runner")
        )

        # Restart button
        self.restart_process_icon = QIcon(
            str(AppInfo().theme_data_folder / "default-icons" / "restart_process.png")
        )
        self.restart_process_button = QToolButton()
        self.restart_process_button.setIcon(self.restart_process_icon)
        self.restart_process_button.clicked.connect(self._do_restart_process)
        self.restart_process_button.setToolTip(
            self.tr("Re-run the process last used by the runner")
        )
        self.restart_process_button.hide()  # Hidden until execute() is called

        # Kill button
        self.kill_process_icon = QIcon(
            str(AppInfo().theme_data_folder / "default-icons" / "kill_process.png")
        )
        self.kill_process_button = QToolButton()
        self.kill_process_button.setIcon(self.kill_process_icon)
        self.kill_process_button.clicked.connect(self._do_kill_process)
        self.kill_process_button.setToolTip(
            self.tr("Kill a process currently being executed by the runner")
        )
        self.kill_process_button.hide()  # Hidden until execute() is called

        # Save output button
        self.save_runner_icon = QIcon(
            str(AppInfo().theme_data_folder / "default-icons" / "save_output.png")
        )
        self.save_runner_output_button = QToolButton()
        self.save_runner_output_button.setIcon(self.save_runner_icon)
        self.save_runner_output_button.clicked.connect(self._do_save_runner_output)
        self.save_runner_output_button.setToolTip(
            self.tr("Save the current output to a file")
        )

    def _setup_progress_bar(self) -> None:
        """Set up the progress bar."""
        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        self.progress_bar.hide()
        self.progress_bar.setObjectName("runner")
        # RIMSORT_LIVE_STEAMCMD_PROGRESS: per-item bar under the batch bar.
        self.steamcmd_item_progress_label = QLabel()
        self.steamcmd_item_progress_label.setObjectName("SteamCMDItemProgressLabel")
        self.steamcmd_item_progress_label.hide()
        self.steamcmd_item_progress_bar = QProgressBar()
        self.steamcmd_item_progress_bar.setObjectName("SteamCMDItemProgress")
        self.steamcmd_item_progress_bar.setRange(0, 100)
        self.steamcmd_item_progress_bar.setValue(0)
        self.steamcmd_item_progress_bar.hide()
        # RIMSORT_STEAMCMD_BATCH_PROGRESS: aggregate byte progress for the whole queue.
        self.steamcmd_batch_progress_label = QLabel()
        self.steamcmd_batch_progress_label.setObjectName("SteamCMDBatchProgressLabel")
        self.steamcmd_batch_progress_label.hide()
        self.steamcmd_batch_progress_bar = QProgressBar()
        self.steamcmd_batch_progress_bar.setObjectName("SteamCMDBatchProgress")
        self.steamcmd_batch_progress_bar.setRange(0, 100)
        self.steamcmd_batch_progress_bar.setValue(0)
        self.steamcmd_batch_progress_bar.hide()

    def _setup_layouts(self) -> None:
        """Set up the widget layouts."""
        # Create layouts
        self.main_layout = QHBoxLayout()
        self.runner_layout = QVBoxLayout()
        self.actions_bar_layout = QVBoxLayout()

        # Add widgets to layouts
        self.runner_layout.addWidget(self.progress_bar)
        self.runner_layout.addWidget(self.steamcmd_batch_progress_label)
        self.runner_layout.addWidget(self.steamcmd_batch_progress_bar)
        self.runner_layout.addWidget(self.steamcmd_item_progress_label)
        self.runner_layout.addWidget(self.steamcmd_item_progress_bar)
        self.runner_layout.addWidget(self.text)

        self.actions_bar_layout.addWidget(self.clear_runner_button)
        self.actions_bar_layout.addWidget(self.restart_process_button)
        self.actions_bar_layout.addWidget(self.kill_process_button)
        self.actions_bar_layout.addWidget(self.save_runner_output_button)

        # Combine layouts
        self.main_layout.addLayout(self.runner_layout)
        self.main_layout.addLayout(self.actions_bar_layout)

        # Set the main layout
        self.setLayout(self.main_layout)

    def closeEvent(self, event: QCloseEvent) -> None:
        self.closing_signal.emit()
        self._do_kill_process()
        self._steamcmd_item_progress_timer.stop()
        self._steamcmd_item_size_executor.shutdown(wait=False, cancel_futures=True)
        event.accept()
        self.destroy()

    def keyPressEvent(self, event: QKeyEvent) -> None:
        if event.key() == Qt.Key.Key_Escape:
            self.exit_window()

    def _do_clear_runner(self) -> None:
        self.text.clear()

    def _do_kill_process(self) -> None:
        """Safely terminate the running process and all its child processes."""
        if not self.process or self.process.state() != QProcess.ProcessState.Running:
            return

        try:
            # Get the parent process ID
            pid = self.process.processId()
            parent_process = psutil.Process(pid)

            # First terminate all child processes
            for child in parent_process.children(recursive=True):
                try:
                    child.terminate()
                except psutil.NoSuchProcess:
                    # Process might have already terminated
                    pass

            # Then terminate the parent process
            try:
                parent_process.terminate()
            except psutil.NoSuchProcess:
                # Process might have already terminated
                pass

            # Wait for the process to finish
            self.process.waitForFinished(3000)  # Wait up to 3 seconds

            # If process is still running, kill it forcefully
            if self.process.state() == QProcess.ProcessState.Running:
                logger.warning("Process did not terminate gracefully, forcing kill")
                self.process.kill()

            self.process_killed = True
            logger.debug(f"Process {pid} terminated successfully")

            if self._is_process_running("steamcmd"):
                self._stop_steamcmd_log_tail()

        except Exception as e:
            logger.error(f"Error killing process: {e}")
            # Try direct kill as fallback
            self.process.kill()

    def _do_restart_process(self) -> None:
        if self.process_last_command != "":
            self.message("\nRestarting last used process...\n")
            self.execute(
                self.process_last_command,
                self.process_last_args,
                environment=self.process_last_environment,
            )

    def _do_save_runner_output(self) -> None:
        """
        Save the current output text to a user-specified file.

        Prompts the user for a file location and saves the current
        contents of the text display to that file.
        """
        # Check if there's any text to save
        if not self.text.toPlainText().strip():
            logger.info("No text to save")
            return

        try:
            # Open file dialog to get save location
            logger.info("Opening file dialog to specify output file")
            file_path = show_dialogue_file(
                mode="save",
                caption=self.tr("Save Runner Output"),
                _dir=os.path.expanduser("~"),
                _filter=self.tr("Text files (*.txt)"),
            )

            # If user canceled, exit
            if not file_path:
                logger.info("File save canceled by user")
                return

            logger.info(f"Saving output to: {file_path}")

            # Save the text content to the file
            try:
                with open(file_path, "w", encoding="utf-8") as outfile:
                    outfile.write(self.text.toPlainText())
                logger.info("Output successfully saved")
            except OSError as e:
                logger.error(f"Error writing to file: {e}")

        except Exception as e:
            logger.error(f"Unexpected error in save operation: {e}")

    def change_progress_bar_color(self, state: str) -> None:
        self.progress_bar.setObjectName(state)
        self.progress_bar.style().unpolish(self.progress_bar)
        self.progress_bar.style().polish(self.progress_bar)

    def execute(
        self,
        command: str,
        args: Sequence[str],
        progress_bar: int | None = None,
        environment: Mapping[str, str] | None = None,
    ) -> None:
        """
        Execute the given command in a new terminal-like GUI

        Args:
            command: Path to the executable
            args: Arguments for the executable
            progress_bar: Value for the progress bar, None to hide progress bar
            environment: Environment variables to override for the subprocess
        """
        logger.info("RunnerPanel subprocess initiating...")
        # Store command info for potential restart
        self.process_last_command = command
        self.process_last_args = args
        self.process_last_environment = dict(environment) if environment else None

        # Show control buttons
        self.restart_process_button.show()
        self.kill_process_button.show()

        # Set up process
        self.process = QProcess(self)
        self.process.setProgram(command)
        self.process.setArguments(args)
        self._apply_process_environment(self.process, environment)
        self.process.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels)
        self.process.readyReadStandardError.connect(self.handle_output)
        self.process.readyReadStandardOutput.connect(self.handle_output)
        self.process.finished.connect(self.finished)

        # Configure progress bar if needed
        if progress_bar is not None:
            self.progress_bar.show()
            if progress_bar > 0:
                # Carry the progress already made by earlier phases so the bar
                # advances continuously rather than snapping back to zero
                self._progress_offset = self.progress_bar.value()
                self.progress_bar.setRange(0, self._progress_offset + progress_bar)
                self.progress_bar.setFormat("%v/%m")
                self.progress_bar.setValue(self._progress_offset)
            else:
                # Todds reports its own totals; only rewind to the carried
                # offset and leave the range for _handle_todds_output to set
                self.progress_bar.setValue(self._progress_offset)

        # Display command being executed (unless in dry run mode)
        if not self.todds_dry_run_support:
            self.message(f"\nExecuting command:\n{command} {' '.join(args)}\n\n")

        is_steamcmd = matches_wrapped_program("steamcmd", command, args)
        if is_steamcmd and self._steamcmd_console_log_path:
            self._start_steamcmd_log_tail()

        # Start the process
        self.process.start()

    @staticmethod
    def _apply_process_environment(
        process: QProcess, environment: Mapping[str, str] | None
    ) -> None:
        """Apply environment overrides while preserving inherited variables."""
        if not environment:
            return

        process_environment = QProcessEnvironment.systemEnvironment()
        for name, value in environment.items():
            process_environment.insert(name, value)
        process.setProcessEnvironment(process_environment)

    def _start_steamcmd_log_tail(self) -> None:
        """Tail SteamCMD console_log.txt for live line-by-line output."""
        log_path = self._steamcmd_console_log_path
        if not log_path:
            return

        self._stop_steamcmd_log_tail(flush=False)

        try:
            self._steamcmd_log_offset = (
                os.path.getsize(log_path) if os.path.exists(log_path) else 0
            )
        except OSError:
            self._steamcmd_log_offset = 0

        self._steamcmd_log_partial = ""

        self._steamcmd_log_timer = QTimer(self)
        self._steamcmd_log_timer.setInterval(150)
        self._steamcmd_log_timer.timeout.connect(self._poll_steamcmd_log)
        self._steamcmd_log_timer.start()

    def _stop_steamcmd_log_tail(self, *, flush: bool = True) -> None:
        """Stop the console_log.txt tail timer and optionally flush remaining bytes."""
        if self._steamcmd_log_timer is not None:
            self._steamcmd_log_timer.stop()
            self._steamcmd_log_timer.deleteLater()
            self._steamcmd_log_timer = None

        if flush:
            self._poll_steamcmd_log(final=True)

    def _poll_steamcmd_log(self, *, final: bool = False) -> None:
        """Read new bytes from console_log.txt and emit complete lines."""
        log_path = self._steamcmd_console_log_path
        if not log_path or not os.path.exists(log_path):
            if final and self._steamcmd_log_partial:
                self.message(self.ansi_escape.sub("", self._steamcmd_log_partial))
                self._steamcmd_log_partial = ""
            return

        try:
            with open(log_path, "rb") as log_file:
                log_file.seek(self._steamcmd_log_offset)
                new_bytes = log_file.read()
                self._steamcmd_log_offset = log_file.tell()
        except OSError as exc:
            logger.debug(f"Failed to read SteamCMD console log: {exc}")
            return

        if not new_bytes:
            if final and self._steamcmd_log_partial:
                self.message(self.ansi_escape.sub("", self._steamcmd_log_partial))
                self._steamcmd_log_partial = ""
            return

        combined = self._steamcmd_log_partial + new_bytes.decode(
            "utf-8", errors="replace"
        )
        combined = combined.replace("\r\n", "\n").replace("\r", "\n")
        lines = combined.split("\n")

        if combined.endswith("\n"):
            self._steamcmd_log_partial = ""
            complete_lines = lines[:-1]
        else:
            self._steamcmd_log_partial = lines.pop() if lines else ""
            complete_lines = lines

        for line in complete_lines:
            cleaned = self.ansi_escape.sub("", line)
            if cleaned:
                self.message(cleaned)

        if final and self._steamcmd_log_partial:
            self.message(self.ansi_escape.sub("", self._steamcmd_log_partial))
            self._steamcmd_log_partial = ""

    def handle_output(self) -> None:
        if (
            self.system == "Windows"
            and self._is_process_running("steamcmd")
            and self._steamcmd_console_log_path
        ):
            return

        data = self.process.readAll()
        stdout = self.ansi_escape.sub(
            "", bytes(data.data()).decode("utf-8", errors="replace")
        )
        if self._is_process_running("steamcmd"):
            for line in stdout.splitlines():
                self.message(line)
        else:
            self.message(stdout)

    def message(self, line: str) -> None:
        """
        Process and display a message in the output panel.

        This method handles special formatting and progress tracking for different
        types of processes (steamcmd, todds, query).

        Args:
            line: The text line to process and display
        """
        # Default behavior is to append the line
        overwrite = False

        # Log the message with appropriate context
        if self._is_process_running("steamcmd"):
            stripped = line.strip()
            if stripped:
                logger.info(f"[SteamCMD] {stripped}")
        elif self.process and self.process.state() == QProcess.ProcessState.Running:
            program_name = self.process.program().replace("\\", "/").split("/")[-1]
            logger.debug(f"[{program_name}]\n{line}")
        else:
            logger.debug(f"{line}")

        # Process specific handlers
        if self._is_process_running("steamcmd"):
            overwrite = self._handle_steamcmd_output(line)
        elif self._is_process_running("todds"):
            overwrite = self._handle_todds_output(line)

        # Handle query progress output (applies to any process)
        query_overwrite = self._handle_query_output(line)
        overwrite = overwrite or query_overwrite

        # Display the line (either by overwriting the last line or appending)
        if overwrite:
            self._overwrite_last_line(line.strip())
        else:
            self.text.appendPlainText(line)

        # Store the line for potential future reference
        self.previous_line = line

    def _is_process_running(self, program_name: str) -> bool:
        """Check if a specific process is currently running."""
        if not self.process:
            return False
        if self.process.state() != QProcess.ProcessState.Running:
            return False
        return matches_wrapped_program(
            program_name, self.process.program(), self.process.arguments()
        )

    # RIMSORT_LIVE_STEAMCMD_PROGRESS
    @staticmethod
    def _format_steamcmd_bytes(value: int) -> str:
        amount = float(max(0, value))
        for unit in ("B", "KiB", "MiB", "GiB", "TiB"):
            if amount < 1024 or unit == "TiB":
                return f"{amount:.1f} {unit}"
            amount /= 1024
        return f"{amount:.1f} TiB"

    def _steamcmd_item_staging_dir(self) -> Path | None:
        wrapper = self._steamcmd_wrapper
        if wrapper is None or not wrapper.steamcmd_steam_path:
            return None
        return (
            Path(wrapper.steamcmd_steam_path)
            / "steamapps"
            / "workshop"
            / "downloads"
            / "294100"
            / str(self._steamcmd_item_pfid)
        )

    def _start_steamcmd_item_progress(self, pfid: str) -> None:
        self._steamcmd_item_pfid = pfid
        self._steamcmd_item_expected_bytes = 0
        self._steamcmd_item_last_bytes = 0
        self._steamcmd_item_last_sample = monotonic()
        self._steamcmd_item_speed = 0.0
        self._steamcmd_item_title = ""

        # The Steam API lookup runs off the GUI thread so a slow API response
        # cannot freeze the Runner window. file_size is the expected Workshop size.
        self._steamcmd_item_size_future = self._steamcmd_item_size_executor.submit(
            ISteamRemoteStorage_GetPublishedFileDetails, [pfid]
        )

        self.steamcmd_item_progress_bar.setRange(0, 0)
        self.steamcmd_item_progress_bar.setFormat("Waiting for size information…")
        self.steamcmd_item_progress_bar.setValue(0)
        self.steamcmd_item_progress_label.setText(
            f"Workshop item {pfid}  ·  preparing live progress…"
        )
        self.steamcmd_item_progress_label.show()
        self.steamcmd_item_progress_bar.show()
        if self._steamcmd_batch_pfids:
            self.steamcmd_batch_progress_label.show()
            self.steamcmd_batch_progress_bar.show()
        self._steamcmd_item_progress_timer.start()
        self._poll_steamcmd_item_progress()

    def _scan_steamcmd_item_bytes(self, folder: Path) -> int:
        """Sum regular files in the active staging folder without following symlinks."""
        total = 0
        if not folder.is_dir():
            return total
        for directory, dirs, files in os.walk(folder, followlinks=False):
            dirs[:] = [
                name for name in dirs
                if not (Path(directory) / name).is_symlink()
            ]
            for name in files:
                path = Path(directory) / name
                try:
                    if path.is_symlink():
                        continue
                    total += path.stat(follow_symlinks=False).st_size
                except OSError:
                    continue
        return total

    def _update_steamcmd_batch_progress(self, current_bytes: int = 0) -> None:
        """Update aggregate byte progress, estimated size, speed, and ETA."""
        pfids = self._steamcmd_batch_pfids
        if not pfids:
            return

        total_items = len(pfids)
        completed_items = len(self._steamcmd_batch_completed_bytes)
        completed_bytes = sum(self._steamcmd_batch_completed_bytes.values())
        downloaded_bytes = completed_bytes + max(0, int(current_bytes))
        expected_bytes = self._steamcmd_batch_expected_bytes
        sized_items = len(self._steamcmd_batch_expected_by_pfid)
        sizes_complete = (
            self._steamcmd_batch_size_lookup_done
            and sized_items == total_items
            and expected_bytes > 0
        )
        all_complete = completed_items >= total_items

        downloaded_text = self._format_steamcmd_bytes(downloaded_bytes)

        # A completed batch should report observed bytes, not compare them to
        # Workshop file_size metadata: that value is an estimate and often
        # differs from the bytes present in SteamCMD's staging directory.
        if all_complete:
            self.steamcmd_batch_progress_label.setText(
                f"Batch {completed_items}/{total_items} items  ·  "
                f"{downloaded_text} received  ·  Completed"
            )
            self.steamcmd_batch_progress_bar.setRange(0, 100)
            self.steamcmd_batch_progress_bar.setValue(100)
            self.steamcmd_batch_progress_bar.setFormat("100%")
            return

        speed = self._steamcmd_batch_speed
        speed_text = (
            f"{self._format_steamcmd_bytes(int(speed))}/s"
            if speed > 0
            else "measuring speed…"
        )

        if sizes_complete:
            expected_text = self._format_steamcmd_bytes(expected_bytes)
            remaining = max(0, expected_bytes - downloaded_bytes)
            if speed > 0 and remaining > 0:
                seconds = int(remaining / speed)
                if seconds >= 3600:
                    eta_text = f"{seconds // 3600}h {(seconds % 3600) // 60}m remaining"
                elif seconds >= 60:
                    eta_text = f"{seconds // 60}m {seconds % 60}s remaining"
                else:
                    eta_text = f"{seconds}s remaining"
            elif remaining == 0:
                eta_text = "finishing…"
            else:
                eta_text = "estimating…"

            label = (
                f"Batch {completed_items}/{total_items} items  ·  "
                f"{downloaded_text} / {expected_text} (Workshop estimate)  ·  "
                f"{speed_text}  ·  {eta_text}"
            )
            percent = min(99, int(downloaded_bytes * 100 / expected_bytes))
            self.steamcmd_batch_progress_bar.setRange(0, 100)
            self.steamcmd_batch_progress_bar.setValue(percent)
            self.steamcmd_batch_progress_bar.setFormat(f"{percent}%")
        else:
            if self._steamcmd_batch_size_lookup_done:
                size_status = f"sizes known for {sized_items}/{total_items} items"
            else:
                size_status = f"looking up sizes ({sized_items}/{total_items})"
            label = (
                f"Batch {completed_items}/{total_items} items  ·  "
                f"{downloaded_text} observed  ·  {speed_text}  ·  "
                f"{size_status}  ·  ETA unavailable"
            )
            self.steamcmd_batch_progress_bar.setRange(0, 0)
            self.steamcmd_batch_progress_bar.setFormat("Calculating batch size…")

        self.steamcmd_batch_progress_label.setText(label)

    def _poll_steamcmd_item_progress(self) -> None:
        batch_future = self._steamcmd_batch_size_future
        if batch_future is not None and batch_future.done():
            self._steamcmd_batch_size_future = None
            try:
                metadata, _failed, _errors = batch_future.result()
                for item in metadata or []:
                    pfid_key = str(item.get("publishedfileid", ""))
                    if pfid_key not in self._steamcmd_batch_pfids:
                        continue
                    try:
                        file_size = int(item.get("file_size", 0) or 0)
                    except (TypeError, ValueError):
                        file_size = 0
                    if file_size > 0:
                        self._steamcmd_batch_expected_by_pfid[pfid_key] = file_size
                self._steamcmd_batch_expected_bytes = sum(
                    self._steamcmd_batch_expected_by_pfid.values()
                )
            except Exception as exc:
                logger.debug(f"Could not obtain Workshop batch sizes: {exc}")
            finally:
                self._steamcmd_batch_size_lookup_done = True
                self._update_steamcmd_batch_progress(current_bytes=0)

        pfid = self._steamcmd_item_pfid
        if not pfid:
            if self._steamcmd_batch_size_future is None:
                self._steamcmd_item_progress_timer.stop()
            return

        future = self._steamcmd_item_size_future
        if future is not None and future.done():
            self._steamcmd_item_size_future = None
            try:
                metadata, _failed, _errors = future.result()
                for item in metadata or []:
                    if str(item.get("publishedfileid", "")) == pfid:
                        try:
                            self._steamcmd_item_expected_bytes = int(
                                item.get("file_size", 0) or 0
                            )
                        except (TypeError, ValueError):
                            self._steamcmd_item_expected_bytes = 0
                        self._steamcmd_item_title = str(item.get("title") or "")
                        break
            except Exception as exc:
                logger.debug(
                    f"Could not obtain Workshop file size for {pfid}: {exc}"
                )

        folder = self._steamcmd_item_staging_dir()
        current_bytes = self._scan_steamcmd_item_bytes(folder) if folder else 0
        now = monotonic()
        elapsed = max(now - self._steamcmd_item_last_sample, 0.001)
        delta = current_bytes - self._steamcmd_item_last_bytes
        instant_speed = max(0, delta) / elapsed
        # Smooth one-second sampling noise while responding quickly to changes.
        self._steamcmd_item_speed = (
            instant_speed
            if self._steamcmd_item_speed <= 0
            else 0.65 * self._steamcmd_item_speed + 0.35 * instant_speed
        )
        self._steamcmd_item_last_bytes = current_bytes
        self._steamcmd_item_last_sample = now

        # Count positive staging-file growth across item boundaries for batch speed.
        if delta > 0:
            self._steamcmd_batch_transferred_bytes += delta
        batch_elapsed = max(now - self._steamcmd_batch_last_sample, 0.001)
        batch_delta = max(
            0,
            self._steamcmd_batch_transferred_bytes
            - self._steamcmd_batch_last_sampled_bytes,
        )
        batch_instant_speed = batch_delta / batch_elapsed
        self._steamcmd_batch_speed = (
            batch_instant_speed
            if self._steamcmd_batch_speed <= 0
            else 0.65 * self._steamcmd_batch_speed + 0.35 * batch_instant_speed
        )
        self._steamcmd_batch_last_sampled_bytes = self._steamcmd_batch_transferred_bytes
        self._steamcmd_batch_last_sample = now

        expected = self._steamcmd_item_expected_bytes
        if expected > 0:
            percent = min(99, int(current_bytes * 100 / expected))
            self.steamcmd_item_progress_bar.setRange(0, 100)
            self.steamcmd_item_progress_bar.setValue(percent)
            self.steamcmd_item_progress_bar.setFormat(f"{percent}%")
            expected_text = self._format_steamcmd_bytes(expected)
            remaining = max(0, expected - current_bytes)
            eta = (
                f"{int(remaining / self._steamcmd_item_speed)}s remaining"
                if self._steamcmd_item_speed > 0 and remaining > 0
                else ("finishing…" if remaining == 0 else "estimating…")
            )
        else:
            self.steamcmd_item_progress_bar.setRange(0, 0)
            self.steamcmd_item_progress_bar.setFormat("Downloading")
            expected_text = "size unknown"
            eta = "ETA unavailable"

        title = f"{self._steamcmd_item_title}  ·  " if self._steamcmd_item_title else ""
        speed_text = (
            f"{self._format_steamcmd_bytes(int(self._steamcmd_item_speed))}/s"
            if self._steamcmd_item_speed > 0
            else "measuring speed…"
        )
        self.steamcmd_item_progress_label.setText(
            f"{title}{pfid}  ·  "
            f"{self._format_steamcmd_bytes(current_bytes)} / {expected_text}  ·  "
            f"{speed_text}  ·  {eta}"
        )
        self._update_steamcmd_batch_progress(current_bytes=current_bytes)

    def _finish_steamcmd_item_progress(self, success: bool) -> None:
        pfid = self._steamcmd_item_pfid
        if not pfid:
            return
        if self._steamcmd_batch_size_future is None:
            self._steamcmd_item_progress_timer.stop()

        # SteamCMD may move/remove its staging folder before emitting the
        # success line. Preserve the last byte count observed while it existed.
        folder = self._steamcmd_item_staging_dir()
        final_scan = self._scan_steamcmd_item_bytes(folder) if folder else 0
        final_bytes = max(final_scan, self._steamcmd_item_last_bytes)

        title = self._steamcmd_item_title.strip()
        item_name = f"{title}  ·  {pfid}" if title else pfid
        expected = self._steamcmd_item_expected_bytes
        size_text = self._format_steamcmd_bytes(final_bytes)
        if expected > 0:
            size_text += f" / {self._format_steamcmd_bytes(expected)}"

        if success:
            self._steamcmd_batch_completed_bytes[pfid] = final_bytes
            self.steamcmd_item_progress_bar.setRange(0, 100)
            self.steamcmd_item_progress_bar.setValue(100)
            self.steamcmd_item_progress_bar.setFormat("100%")
            self.steamcmd_item_progress_label.setText(
                f"Completed {item_name}  ·  {size_text} downloaded"
            )
        else:
            self.steamcmd_item_progress_label.setText(
                f"Download failed: {item_name}  ·  {size_text} received"
            )
        self._update_steamcmd_batch_progress(current_bytes=0)
        self._steamcmd_item_pfid = None

    def _handle_steamcmd_output(self, line: str) -> bool:
        """
        Process steamcmd-specific output.

        Returns:
            bool: True if the line should overwrite the previous line
        """
        overwrite = False

        # Track current download item
        if "Downloading item " in line:
            match = search(r"Downloading item (\d+)...", line)
            if match:
                self.steamcmd_current_pfid = match.group(1)
                self._start_steamcmd_item_progress(match.group(1))

        # Determine if this line should overwrite the previous one
        if any(
            pattern in line
            for pattern in [
                "] Downloading update (",
                "] Installing update",
                "] Extracting package",
            ]
        ):
            overwrite = True

        # Format specific lines for better readability
        if "workshop_download_item" in line:
            line = line.replace("workshop_download_item", "\n\nworkshop_download_item")
        elif ") quit" in line:
            line = line.replace(") quit", ")\n\nquit")

        # Handle download success and errors
        if (
            f"Success. Downloaded item {self.steamcmd_current_pfid}" in line
            and self.steamcmd_current_pfid in self.steamcmd_download_tracking
        ):
            # Remove the current PFID from tracking if it was successfully downloaded
            self.steamcmd_download_tracking.remove(self.steamcmd_current_pfid)
            EventBus().steamcmd_mod_download_succeeded.emit(self.steamcmd_current_pfid)
            self.progress_bar.setValue(self.progress_bar.value() + 1)
            self._finish_steamcmd_item_progress(success=True)
        elif "ERROR! Download item " in line:
            if self._steamcmd_item_pfid:
                self._finish_steamcmd_item_progress(success=False)
            # Track failed downloads
            match = search(r"ERROR! Download item (\d+)", line)
            if match:
                pfid = match.group(1)
                if pfid not in self.steamcmd_download_tracking:
                    self.steamcmd_download_tracking.append(pfid)
        elif "ERROR! Not logged on." in line:
            # Handle login error specifically
            self.login_error = True

        return overwrite

    def _handle_todds_output(self, line: str) -> bool:
        """
        Process todds-specific output.

        Returns:
            bool: True if the line should overwrite the previous line
        """
        match = search(r"Progress: (\d+)/(\d+)", line)
        if match:
            self.progress_bar.setRange(
                self._progress_offset, self._progress_offset + int(match.group(2))
            )
            self.progress_bar.setValue(self._progress_offset + int(match.group(1)))
            return True
        return False

    def _handle_query_output(self, line: str) -> bool:
        """
        Process query-specific output.

        Returns:
            bool: True if the line should overwrite the previous line
        """
        match = search(
            r"IPublishedFileService/(QueryFiles|GetDetails) (page|chunk) \[(\d+)\/(\d+)\]",
            line,
        )
        if match:
            _operation, _pagination, start, end = match.groups()
            self.progress_bar.setRange(
                self._progress_offset, self._progress_offset + int(end)
            )
            self.progress_bar.setValue(self._progress_offset + int(start))
            return True
        return self._handle_todds_output(line)

    def _overwrite_last_line(self, text: str) -> None:
        """Replace the last line in the text display with the given text."""
        cursor = self.text.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        cursor.movePosition(
            QTextCursor.MoveOperation.StartOfLine,
            QTextCursor.MoveMode.KeepAnchor,
        )
        cursor.removeSelectedText()
        cursor.insertText(text)

    def finished(self) -> None:
        """
        Handle process completion, including success/failure reporting and cleanup.

        If the completed process was a SteamCMD batch download and additional
        batches are still pending, the next batch is started automatically
        instead of showing the final completion dialog.
        """
        # Skip detailed output in dry run mode
        if not self.todds_dry_run_support:
            # Show completion status
            status_message = (
                "Subprocess killed!" if self.process_killed else "Subprocess completed."
            )
            self.message(status_message)
            self.process_killed = False  # Reset the kill flag

            # Handle process-specific completion tasks
            if "SteamCMD" in self.windowTitle():
                # If more batches remain, start the next one instead of
                # finalising.  _handle_steamcmd_completion() is only called
                # once every batch has been processed.
                if self._pending_steamcmd_batches and not self.redownloading:
                    self._start_next_steamcmd_batch()
                    return
                self._stop_steamcmd_log_tail()
                self._handle_steamcmd_completion()
            elif "todds" in self.windowTitle():
                self._handle_todds_completion()

        # Always clean up the process
        if not self.redownloading:
            self.process.terminate()
            self.process_complete()

    def _start_next_steamcmd_batch(self) -> None:
        """Pop the next pending batch and start a new SteamCMD process for it."""
        next_batch = self._pending_steamcmd_batches.pop(0)
        self._steamcmd_batch_index += 1
        total_batches = self._steamcmd_batch_index + len(self._pending_steamcmd_batches)

        self.message(
            f"\nBatch {self._steamcmd_batch_index}/{total_batches}: downloading {len(next_batch)} mod(s)..."
        )

        # _steamcmd_wrapper is the SteamcmdInterface instance set by download_mods()
        wrapper = self._steamcmd_wrapper
        if wrapper is None:
            logger.error(
                "_start_next_steamcmd_batch: no wrapper reference stored on runner"
            )
            return

        script_path = wrapper._build_download_script(next_batch)
        self.message(f"Compiled & using script: {script_path}")

        # Re-wire the finished signal before starting the new process.
        program, script_args = apply_launch_prefix(
            self._steamcmd_executable, [f'+runscript "{script_path}"']
        )
        self.process = QProcess(self)
        self.process.setProgram(program)
        self.process.setArguments(script_args)
        self._apply_process_environment(self.process, self._steamcmd_environment)
        self.process.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels)
        self.process.readyReadStandardError.connect(self.handle_output)
        self.process.readyReadStandardOutput.connect(self.handle_output)
        self.process.finished.connect(self.finished)
        self.process.start()

    def _handle_steamcmd_completion(self) -> None:
        """Handle SteamCMD-specific completion tasks."""
        # Check if there are any failed downloads to report
        if len(self.steamcmd_download_tracking) == 0:
            self._update_steamcmd_batch_progress(current_bytes=0)
            self.change_progress_bar_color("success")
            return

        # Check and Handle login error
        if self.login_error:
            self.change_progress_bar_color("error")
            show_warning(
                title=self.tr("SteamCMD Downloader Login error"),
                text=self.tr(
                    "SteamCMD reported a login error. Please ensure you are connected to internet and steamcmd is not blocked by your firewall."
                ),
            )

        # Handle failed downloads
        self.change_progress_bar_color("failure")

        # Resolve mod names for failed downloads
        pfids_to_name = self._resolve_mod_names()

        # Compile details of failed mods for the report
        details = "\n".join(
            f"{pfids_to_name.get(pfid, f'Mod name not found (ID: {pfid})')}"
            for pfid in self.steamcmd_download_tracking
        )
        # Prompt user for action on failed mods
        answer = show_dialogue_conditional(
            title=self.tr("SteamCMD downloader"),
            text=self.tr(
                "SteamCMD failed to download mod(s)! Would you like to retry download of the mods that failed?<br><br>"
                "Click 'Show Details' to see a list of mods that failed."
            ),
            details=details,
        )
        if answer == QMessageBox.StandardButton.Yes:
            self.redownloading = True
            EventBus().do_steamcmd_download.emit(self.steamcmd_download_tracking)
            self.exit_window()

        else:
            self.redownloading = False
            logger.debug("User declined re-download of failed mods.")

    def _resolve_mod_names(self) -> dict[str, str]:
        """
        Resolve mod names for failed downloads from local DB or Steam API.

        Returns:
            Dictionary mapping mod IDs to mod names
        """
        pfids_to_name = {}
        failed_mods_no_names = []

        # First try to resolve from local database
        if self.steam_db:
            for failed_mod_pfid in self.steamcmd_download_tracking:
                mod_info = self.steam_db.get(failed_mod_pfid)
                if mod_info:
                    mod_name = mod_info.steamName or mod_info.name
                    if mod_name:
                        pfids_to_name[failed_mod_pfid] = mod_name
                    else:
                        failed_mods_no_names.append(failed_mod_pfid)
                else:
                    failed_mods_no_names.append(failed_mod_pfid)

        # For mods not found in local DB, try Steam API
        if failed_mods_no_names:
            try:
                mod_details_lookup, _, _ = ISteamRemoteStorage_GetPublishedFileDetails(
                    failed_mods_no_names
                )
                if mod_details_lookup:
                    for mod_metadata in mod_details_lookup:
                        mod_title = mod_metadata.get("title")
                        if mod_title:
                            pfids_to_name[mod_metadata["publishedfileid"]] = mod_title
            except Exception as e:
                logger.error(f"Error fetching mod details from Steam API: {e}")

        return pfids_to_name

    def _handle_todds_completion(self) -> None:
        """Handle TODDS-specific completion tasks."""
        self.change_progress_bar_color("success")

    def process_complete(self) -> None:
        if self.auto_close_on_complete:
            self.exit_window()
        else:
            diag = BinaryChoiceDialog(
                title=self.tr("Process Complete"),
                text=self.tr("Process complete, you can close the window."),
                positive_text=self.tr("Close Window"),
                negative_text=self.tr("Ok"),
            )
            if diag.exec_is_positive():
                self.exit_window()

    def exit_window(self) -> None:
        """Clean up resources when the process window is closed."""
        self.close()
        EventBus().do_metadata_refresh_cache.emit()

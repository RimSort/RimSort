import os
import platform
import shutil
import sys
import tarfile
from io import BytesIO
from pathlib import Path
from tempfile import gettempdir
from typing import Any
from zipfile import ZipFile

from loguru import logger
from PySide6.QtCore import QCoreApplication
from PySide6.QtWidgets import QMessageBox

from app.models.settings import Instance, Settings
from app.utils import http, symlink
from app.utils.event_bus import EventBus
from app.utils.generic import apply_launch_prefix, handle_remove_read_only
from app.utils.generic import rmtree as g_rmtree
from app.utils.steam.steamcmd.executable_check import (
    diagnose_steamcmd_executable,
    multilib_hint,
)
from app.views.dialogue import (
    BinaryChoiceDialog,
    InformationBox,
    show_dialogue_conditional,
    show_fatal_error,
    show_warning,
)
from app.windows.runner_panel import RunnerPanel

# Maximum number of workshop items to download in a single SteamCMD invocation.
# SteamCMD's internal vprof profiler has a fixed-size thread table
# (MAX_THREADS_TO_VPROF_AT_ONCE). Exceeding it produces:
#   src/tier0/vprof.cpp: No room for new profile in vprof thread profile list
# and causes downloads to time-out.  Keeping batches small avoids the limit.
STEAMCMD_BATCH_SIZE = 25


class SteamcmdInterface:
    """
    Create SteamcmdInterface object to provide an interface for SteamCMD functionality
    """

    _instance: None | SteamcmdInterface = None

    def __new__(cls, *args: Any, **kwargs: Any) -> SteamcmdInterface:  # noqa: PYI034
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, steamcmd_prefix: str, validate: bool) -> None:
        if not hasattr(self, "initialized"):
            self.initialized = True
            super().__init__()
            logger.debug("Initializing SteamcmdInterface")
            self.initialize_prefix(steamcmd_prefix, validate)

            EventBus().do_clear_steamcmd_depot_cache.connect(
                lambda: self.clear_depot_cache()
            )
            self.translate = QCoreApplication.translate
            logger.debug("Finished SteamcmdInterface initialization")

    def initialize_prefix(self, steamcmd_prefix: str, validate: bool) -> None:
        self.setup = False
        self.steamcmd_prefix = steamcmd_prefix
        self.steamcmd_install_path = str(Path(self.steamcmd_prefix) / "steamcmd")
        self.steamcmd_depotcache_path = str(
            Path(self.steamcmd_install_path) / "depotcache"
        )
        self.steamcmd_steam_path = str(Path(self.steamcmd_prefix) / "steam")
        self.system = platform.system()
        self.validate_downloads = validate

        if self.system == "Darwin":
            self.steamcmd_url = (
                "https://steamcdn-a.akamaihd.net/client/installer/steamcmd_osx.tar.gz"
            )
            self.steamcmd = str(Path(self.steamcmd_install_path) / "steamcmd.sh")
        elif self.system == "Linux":
            self.steamcmd_url = (
                "https://steamcdn-a.akamaihd.net/client/installer/steamcmd_linux.tar.gz"
            )
            self.steamcmd = str(Path(self.steamcmd_install_path) / "steamcmd.sh")
        elif self.system == "Windows":
            self.steamcmd_url = (
                "https://steamcdn-a.akamaihd.net/client/installer/steamcmd.zip"
            )
            self.steamcmd = str(Path(self.steamcmd_install_path) / "steamcmd.exe")
        else:
            show_fatal_error(
                "SteamcmdInterface",
                f"Found platform {self.system}. steamcmd is not supported on this platform.",
            )
            return

        self.steamcmd_appworkshop_acf_path = str(
            Path(self.steamcmd_steam_path)
            / "steamapps"
            / "workshop"
            / "appworkshop_294100.acf"
        )
        self.steamcmd_content_path = str(
            Path(self.steamcmd_steam_path) / "steamapps" / "workshop" / "content"
        )

        for directory in (self.steamcmd_install_path, self.steamcmd_steam_path):
            try:
                if not os.path.isdir(directory):
                    os.makedirs(directory)
            except OSError as exc:
                self.steamcmd = ""
                logger.warning(
                    f"Could not prepare SteamCMD directory {directory}: {exc}"
                )
                return

        self.setup = self.check_for_steamcmd(steamcmd_prefix)

    @classmethod
    def instance(cls, *args: Any, **kwargs: Any) -> SteamcmdInterface:
        if cls._instance is None:
            cls._instance = cls(*args, **kwargs)
        elif args or kwargs:
            raise ValueError("SteamcmdInterface instance has already been initialized.")
        return cls._instance

    @staticmethod
    def create_symlink(
        src_path: str,
        dst_path: str,
        force: bool = False,
        show_dialogues: bool = True,
        runner: RunnerPanel | None = None,
    ) -> bool:
        """
                Creates a symlink/junction from src_path to dst_path.

                Note that this method will not convert relative paths to absolute paths before system calls.
        # jscpd:ignore-start
                To ensure that compatibility with Windows, src_path must exist and be a directory.

                If the dst_path exists and force is False:
                    - If dst_path is a symlink/junction, it will be unlinked re-created based on method args.
                    - If dst_path is a directory and empty, it will be deleted.
                    - If dst_path is a directory and not empty, it will safely fail and return False.
        # jscpd:ignore-end
        # jscpd:ignore-start
                    - If dst_path is a file, it will safely fail and return False.
                If the dst_path exists and force is True:
        # jscpd:ignore-start
                    - dst_path will be removed (even if it is a non-empty directory) and re-created based on method args, even if it already exists.

                :param src_path: The source path/target to create the symlink from. Must be a directory
                :type src_path: str
                :param dst_path: The destination path to create the symlink to.
                :type dst_path: str
        # jscpd:ignore-end
                :param force: Force the creation of the symlink/junction, even if the dst_path exists. Default is False.
                :type force: bool
                :param show_dialogues: Show conditional dialogues to the user on fixable failures. Default is True.
                :type show_dialogues: bool
                :param runner: A RunnerPanel to interact with. Default is None.
        # jscpd:ignore-end
                :type runner: RunnerPanel
                :return: True if the symlink/junction was created successfully. False otherwise.
        """
        if runner is not None:
            runner.message(f"[{src_path}] -> " + dst_path)

        try:
            symlink.create_symlink(src_path, dst_path, force=force)
            return True
        except symlink.SymlinkDstNotEmptyError as e:
            return SteamcmdInterface._create_symlink_retry(
                src_path,
                dst_path,
                show_dialogues,
                force,
                "The symlink destination exists and is a non-empty directory.",
                "Would you like to delete the existing directory and its contents and retry creating the symlink?",
                "Delete Directory and Retry",
                e,
                runner,
            )

        except symlink.SymlinkDstIsFileError as e:
            return SteamcmdInterface._create_symlink_retry(
                src_path,
                dst_path,
                show_dialogues,
                force,
                "The symlink destination exists and is a file.",
                "Would you like to delete the existing file and retry creating the symlink?",
                "Delete File and Retry",
                e,
                runner,
            )

        except symlink.SymlinkDstParentNotExistError as e:
            return SteamcmdInterface._create_symlink_retry(
                src_path,
                dst_path,
                show_dialogues,
                force,
                "The symlink destination parent directory does not exist.",
                "Would you like to create the parent directory and retry creating the symlink?",
                "Create Parent Directory and Retry",
                e,
                runner,
            )

        except Exception as e:
            if runner is not None:
                runner.message(
                    f"Failed to create symlink. Error: {type(e).__name__}: {e!s}"
                )
            show_warning(
                "Failed to Create Symlink",
                f"Failed to create symlink for {sys.platform}",
                details=f"Error: {type(e).__name__}: {e!s}",
            )

            return False

    @staticmethod
    def _create_symlink_retry(
        src_path: str,
        dst_path: str,
        show_dialogues: bool,
        force: bool,
        choice_text: str,
        choice_info: str,
        choice_postive_text: str,
        e: Exception,
        runner: RunnerPanel | None = None,
    ) -> bool:
        """Helper function to check if the appropriate to ask if the user wants to retry creating a symlink,
        and to ask if the user wants to retry creating a symlink.

        If force is True this method will return False as the mitigation would have to just retry with force set as True.
        If show_dialogues is False this method will return False as the choice dialogues is not to be shown.

        If the user chooses to retry, this method will call create_symlink with force set as True and return the result.

        :param src_path: The source path/target to create the symlink from. Must be a directory
        :type src_path: str
        :param dst_path: The destination path to create the symlink to.
        :type dst_path: str
        :param force: Force the creation of the symlink/junction, even if the dst_path exists. Default is False.
        :type force: bool
        :param show_dialogues: Show conditional dialogues to the user on fixable failures. Default is True.
        :type show_dialogues: bool
        :param choice_text: Choice text for the dialogue
        :type choice_text: str
        :param choice_info: Choice info for the dialogue
        :type choice_info: str
        :param choice_postive_text: Choice positive text for the dialogue
        :type choice_postive_text: str
        :param e: The exception that was raised
        :type e: Exception
        :param runner: A RunnerPanel to interact with. Default is None.
        :type runner: RunnerPanel
        :return: True if the symlink/junction was created successfully. False otherwise.
        :rtype: bool
        """
        msg = f"Failed to create symlink. Error: {type(e).__name__}: {e!s}"
        if runner is not None:
            runner.message(msg)

        if not show_dialogues or force:
            return False

        diag = BinaryChoiceDialog(
            title="Symlink Creation Failed",
            text=choice_text,
            information=choice_info,
            details=msg,
            positive_text=choice_postive_text,
        )

        if diag.exec_is_positive():
            return SteamcmdInterface.create_symlink(
                src_path,
                dst_path,
                force=True,
                show_dialogues=show_dialogues,
                runner=runner,
            )

        return False

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    @property
    def console_log_path(self) -> Path:
        return Path(self.steamcmd_install_path) / "logs" / "console_log.txt"

    def _get_process_environment(self) -> dict[str, str] | None:
        """Return an isolated environment for SteamCMD on Linux.

        SteamCMD otherwise shares the desktop Steam client's configuration under
        the user's home directory and can overwrite its ``libraryfolders.vdf``.
        Other platforms retain their existing inherited environment.
        """
        if self.system != "Linux":
            return None

        home_path = Path(self.steamcmd_prefix).expanduser().resolve() / "home"
        config_path = home_path / ".config"
        data_path = home_path / ".local" / "share"
        config_path.mkdir(parents=True, exist_ok=True)
        data_path.mkdir(parents=True, exist_ok=True)
        return {
            "HOME": str(home_path),
            "XDG_CONFIG_HOME": str(config_path),
            "XDG_DATA_HOME": str(data_path),
        }

    def _build_download_script(self, publishedfileids: list[str]) -> str:
        """Write a SteamCMD script for *publishedfileids* and return its path.

        :param publishedfileids: Workshop IDs to include in this script.
        :return: Absolute path to the written script file.
        """
        download_cmd = "workshop_download_item 294100"
        script_lines = [
            f'force_install_dir "{self.steamcmd_steam_path}"',
            "login anonymous",
        ]
        for pfid in publishedfileids:
            if self.validate_downloads:
                script_lines.append(f"{download_cmd} {pfid} validate")
            else:
                script_lines.append(f"{download_cmd} {pfid}")
        script_lines.append("quit\n")

        script_path = str(Path(gettempdir()) / "steamcmd_script.txt")
        with open(script_path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(script_lines))
        return script_path

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def download_mods(
        self,
        publishedfileids: list[str],
        runner: RunnerPanel,
        clear_cache: bool = False,
    ) -> None:
        """
        Download a list of Workshop mods via SteamCMD.

        To avoid the Steam vprof thread-profiler overflow
        (``src/tier0/vprof.cpp: No room for new profile in vprof thread
        profile list, grow MAX_THREADS_TO_VPROF_AT_ONCE``) the IDs are
        split into batches of at most :data:`STEAMCMD_BATCH_SIZE` items.
        SteamCMD is invoked once per batch; the runner chains batches
        automatically via its ``_pending_steamcmd_batches`` queue.

        https://developer.valvesoftware.com/wiki/SteamCMD

        :param publishedfileids: Workshop IDs to download.
        :param runner: RunnerPanel used to display output and run the process.
        :param clear_cache: Clear the SteamCMD depot cache before downloading.
        """
        runner.message("Checking for steamcmd...")
        if not self.setup:
            runner.message("SteamCMD was not found. Please setup SteamCMD first!")
            self.on_steamcmd_not_found(runner=runner)
            return

        total = len(publishedfileids)
        runner.message(
            f"Got it: {self.steamcmd}\n"
            f"Downloading list of {total} publishedfileid(s) to: {self.steamcmd_steam_path}\n"
            f"(splitting into batches of up to {STEAMCMD_BATCH_SIZE} to avoid SteamCMD vprof overflow)"
        )

        if clear_cache:
            self.clear_depot_cache(runner=runner)

        # Build all batch lists up-front; stored on the runner so the
        # finished() callback can chain them without needing a reference
        # back to this wrapper.
        batches: list[list[str]] = [
            publishedfileids[i : i + STEAMCMD_BATCH_SIZE]
            for i in range(0, total, STEAMCMD_BATCH_SIZE)
        ]

        # Stash the queue on the runner instance so finished() can pop it.
        runner._pending_steamcmd_batches = batches[1:]
        runner._steamcmd_executable = self.steamcmd
        runner._steamcmd_wrapper = self
        runner._steamcmd_environment = self._get_process_environment()

        # Kick off the first batch immediately.
        batch_num = 1
        num_batches = len(batches)
        first_batch = batches[0]
        runner.message(
            f"\nBatch {batch_num}/{num_batches}: downloading {len(first_batch)} mod(s)..."
        )
        script_path = self._build_download_script(first_batch)
        runner.message(f"Compiled & using script: {script_path}")
        runner._steamcmd_console_log_path = str(self.console_log_path)
        program, script_args = apply_launch_prefix(
            self.steamcmd, [f'+runscript "{script_path}"']
        )
        runner.execute(
            program,
            script_args,
            total,
            environment=runner._steamcmd_environment,
        )

    def download_game_version(
        self,
        username: str,
        install_dir: str,
        manifests: list[tuple[int, str]],
    ) -> None:
        """Download specific game depots (base game + DLCs) via SteamCMD.

        Because ``download_depot`` requires interactive authentication
        (password and Steam Guard) **and** ignores ``force_install_dir``,
        we spawn SteamCMD inside a dedicated terminal window.  A small
        helper Python script is written to disk and executed there; it
        drives SteamCMD, copies the downloaded depots into *install_dir*,
        and keeps the terminal open so any error output remains visible.

        Configuration (paths, depot list) is passed to the helper script
        as a base-64-encoded JSON blob on the command line, avoiding all
        string-escaping pitfalls.

        :param username:    Steam account name (password is entered interactively).
        :param install_dir: Destination directory for the game files.
        :param manifests:   List of ``(depot_id, manifest_id)`` tuples.
        """
        if not self.setup:
            logger.error("SteamCMD is not set up.")
            return

        import base64
        import json
        import subprocess
        import tempfile
        import textwrap

        # ── 1. Serialise configuration as a base-64 JSON blob ────────────
        config = {
            "steamcmd": self.steamcmd,
            "username": username,
            "install_dir": install_dir,
            "manifests": [
                [depot_id, manifest_id] for depot_id, manifest_id in manifests
            ],
        }
        config_b64 = base64.b64encode(json.dumps(config).encode()).decode()

        # ── 2. Write the helper script ───────────────────────────────────
        #    This is a *real* Python file with normal indentation – not a
        #    fragile list-of-strings hack.  It receives its configuration
        #    via sys.argv[1] (base-64 JSON) so there are zero escaping
        #    issues regardless of the paths involved.
        helper_source = textwrap.dedent("""\
            import base64
            import json
            import shutil
            import subprocess
            import sys
            import traceback
            from pathlib import Path

            def main() -> None:
                cfg = json.loads(base64.b64decode(sys.argv[1]))
                steamcmd_exe = Path(cfg["steamcmd"])
                install_dir  = Path(cfg["install_dir"])
                username     = cfg["username"]
                manifests    = cfg["manifests"]          # [[depot_id, manifest_id], ...]

                print("=" * 60)
                print("RimSort - SteamCMD Depot Downloader")
                print("=" * 60)
                print(f"\\nSteamCMD : {steamcmd_exe}")
                print(f"Target   : {install_dir}")
                print(f"Depots   : {len(manifests)} to download")

                # download_depot places files under <steamcmd>/steamapps/content/app_294100/
                steamcmd_dir = steamcmd_exe.parent
                app_dir = steamcmd_dir / "steamapps" / "content" / "app_294100"

                # Run SteamCMD ONCE PER DEPOT.  SteamCMD aborts all remaining
                # +download_depot commands when one fails (e.g. "missing license
                # for depot").  By isolating each depot into its own invocation
                # we ensure that owned depots are downloaded even when some DLC
                # depots fail.  After the first login SteamCMD caches the session,
                # so subsequent runs won't re-prompt for password/Steam Guard.
                succeeded: list[str] = []
                failed: list[str] = []

                for i, (depot_id, manifest_id) in enumerate(manifests, 1):
                    depot_id_str = str(depot_id)
                    print(f"\\n{'─' * 60}")
                    print(f"[{i}/{len(manifests)}] Downloading depot {depot_id_str}  (manifest {manifest_id})")
                    print("─" * 60)

                    args = [
                        str(steamcmd_exe),
                        "+login", username,
                        "+download_depot", "294100", depot_id_str, str(manifest_id),
                        "+quit",
                    ]
                    print(f"Command: {' '.join(args)}\\n")

                    result = subprocess.run(
                        args,
                        stdin=sys.stdin,
                        stdout=sys.stdout,
                        stderr=sys.stderr,
                    )
                    print(f"\\nSteamCMD exited with code {result.returncode}")

                    # Check if the depot was actually downloaded
                    depot_dir = app_dir / f"depot_{depot_id_str}"
                    if depot_dir.exists():
                        succeeded.append(depot_id_str)
                        print(f"  OK: depot_{depot_id_str} downloaded successfully.")
                    else:
                        failed.append(depot_id_str)
                        print(f"  FAILED: depot_{depot_id_str} was not downloaded.")
                        print(f"  (Check SteamCMD output above — common cause: missing license/DLC not owned)")

                # ── Copy all successfully downloaded depots ───────────────
                print(f"\\n{'=' * 60}")
                print("Download Summary")
                print("=" * 60)
                print(f"  Succeeded : {len(succeeded)} depot(s)")
                print(f"  Failed    : {len(failed)} depot(s)")
                if failed:
                    print(f"  Failed IDs: {', '.join(failed)}")

                if succeeded:
                    install_dir.mkdir(parents=True, exist_ok=True)
                    print(f"\\nCopying downloaded files to {install_dir} ...")
                    for depot_id_str in succeeded:
                        depot_dir = app_dir / f"depot_{depot_id_str}"
                        if depot_dir.exists():
                            print(f"  Copying depot {depot_id_str} ...")
                            shutil.copytree(depot_dir, install_dir, dirs_exist_ok=True)
                            print(f"  Cleaning up depot {depot_id_str} from SteamCMD cache ...")
                            shutil.rmtree(depot_dir, ignore_errors=True)
                    print("\\nDone!")
                else:
                    print("\\nNo depots were downloaded successfully. Nothing to copy.")

            if __name__ == "__main__":
                try:
                    main()
                except Exception:
                    traceback.print_exc()
                finally:
                    # Always keep the window open so the user can inspect output/errors.
                    input("\\nPress Enter to close this window...")
        """)

        script_path = Path(tempfile.gettempdir()) / "rimsort_steamcmd_download.py"
        script_path.write_text(helper_source, encoding="utf-8")
        logger.info(f"Wrote SteamCMD helper script to {script_path}")

        # ── 3. Launch the helper in a new terminal window ────────────────
        if "__compiled__" in globals():
            # In compiled mode, RimSort.exe is a GUI app without its own console.
            # We use cmd.exe as a CUI host to provide a real console window.
            # - /C terminates cmd.exe after the command finishes.
            # - start /WAIT /B launches RimSort.exe synchronously in the SAME console.
            cmd_args = [
                "cmd.exe",
                "/C",
                "start",
                "/WAIT",
                "/B",
                "",
                sys.executable,
                "--steamcmd-helper",
                str(script_path),
                config_b64,
            ]
        else:
            cmd_args = [sys.executable, str(script_path), config_b64]

        try:
            current_system = platform.system()
            if current_system == "Windows":
                subprocess.Popen(
                    cmd_args,
                    creationflags=getattr(subprocess, "CREATE_NEW_CONSOLE", 0x00000010),
                )
            else:
                raise NotImplementedError(
                    f"Interactive SteamCMD downloads are currently not implemented for {current_system}. "
                    "Maintainers: please feel free to implement this!"
                )

            logger.info("SteamCMD helper launched in a new terminal.")
        except Exception as e:
            logger.error(f"Failed to launch SteamCMD terminal: {e}")
            raise  # Re-raise so the caller can display the error to the user

    def check_for_steamcmd(self, prefix: str) -> bool:
        executable_name = os.path.split(self.steamcmd)[1] if self.steamcmd else None
        if executable_name is None:
            return False
        return os.path.exists(str(Path(prefix) / "steamcmd" / executable_name))

    def on_steamcmd_not_found(
        self,
        runner: RunnerPanel | None = None,
        ask_ignore: bool = False,
        settings: Settings | None = None,
        active_instance: Instance | None = None,
    ) -> bool:
        """Asks if the user wants to setup SteamCMD. If the user chooses to ignore the dialogue, set the steamcmd ignore flag in the settings.

        :param runner: The runner, defaults to None
        :type runner: RunnerPanel | None, optional
        :param ask_ignore: Whether to ask the user to ignore the dialogue, defaults to False
        :type ask_ignore: bool, optional
        :param settings: The settings model used to save steamcmd ignore flag, defaults to None
        :type settings: Settings | None, optional
        :param active_instance: The active instance used to set steamcmd ignore flag, defaults to None
        :type active_instance: Instance | None, optional
        :return: Whenever or not the user chose to ignore the dialogue
        :rtype: bool
        """
        if ask_ignore:
            btn_text = ["&Yes", "&No", "&Don't Ask Again"]
        else:
            btn_text = ["&Yes", "&No"]

        # Translate button texts explicitly before passing to show_dialogue_conditional
        translated_btn_text = [
            self.translate("SteamcmdInterface", btn) for btn in btn_text
        ]
        answer = show_dialogue_conditional(
            title=self.translate("SteamcmdInterface", "RimSort - SteamCMD setup"),
            text=self.translate(
                "SteamcmdInterface",
                "RimSort was unable to find SteamCMD installed in the configured prefix:<br>",
            ),
            information=f"{self.steamcmd_prefix if self.steamcmd_prefix else '<None>'}<br><br>"
            + self.translate("SteamcmdInterface", "Do you want to setup SteamCMD?"),
            button_text_override=translated_btn_text,
        )
        yes_text = self.translate("SteamcmdInterface", "&Yes")
        dont_ask_text = self.translate("SteamcmdInterface", "&Don't Ask Again")

        if answer == yes_text:
            EventBus().do_install_steamcmd.emit()
        if runner:
            runner.close()

        if ask_ignore and answer == dont_ask_text:
            if settings is not None and active_instance is not None:
                active_instance.steamcmd_ignore = True
                settings.save()

            return True
        return False

    def clear_depot_cache(self, runner: RunnerPanel | None = None) -> bool:
        """Clears the steamCMD depot cache.
        Potential workaround for certain weird steamCMD behavior and download failures.

        :param runner: Runner panel if there is one., defaults to None
        :type runner: RunnerPanel | None, optional
        :exception Exception: If the depot cache cannot be cleared

        """
        logger.info("Attempting steamCMD depot cache clear")
        if not self.setup:
            if runner is not None:
                runner.message(
                    "Tried clearing depot cache but SteamCMD was not found. Please setup SteamCMD first!"
                )

            self.on_steamcmd_not_found(runner=runner)
            return False

        depot_cache = Path(self.steamcmd_install_path + "/depotcache")
        if not os.path.exists(depot_cache):
            logger.info(
                f"Skipping depot cache clear. Could not find cache: {depot_cache}"
            )
            if runner is not None:
                runner.message(
                    f"Skipping depot cache clear. Could not find cache: {depot_cache}"
                )
            else:
                InformationBox(
                    title=self.translate("SteamcmdInterface", "Depot Cache Cleared"),
                    text=self.translate(
                        "SteamcmdInterface", "SteamCMD depot cache was already cleared."
                    ),
                ).exec()
            return False

        if g_rmtree(depot_cache):
            logger.info("Depot cache cleared")
            if runner is not None:
                runner.message("Depot cache cleared")
            else:
                InformationBox(
                    title=self.translate("SteamcmdInterface", "Depot Cache Cleared"),
                    text=self.translate(
                        "SteamcmdInterface", "SteamCMD depot cache has been cleared."
                    ),
                ).exec()
            return True

        logger.error("Failed to clear depot cache")
        if runner is not None:
            runner.message("Failed to clear depot cache")

        return False

    def check_steamcmd_runnable(self, runner: RunnerPanel | None = None) -> bool:
        """Verify an installed SteamCMD can actually execute on this host.

        On Linux SteamCMD ships a 32-bit build that needs a 32-bit glibc
        loader. Without it the launcher only says "cannot execute: required
        file not found", naming no package. This inspects the binary instead
        and, when the loader is missing, reports it together with the packages
        that provide it on the host distro (#2475).

        :param runner: Optional runner to write progress into.
        :return: True when SteamCMD is runnable or cannot be judged, else False.
        """
        problem = diagnose_steamcmd_executable(
            Path(self.steamcmd_install_path), system=self.system
        )
        if problem is None:
            return True

        hint = multilib_hint(problem.distro_id)
        logger.error(
            f"SteamCMD binary {problem.binary} requires {problem.missing_loader},"
            f" which does not exist on this system. Suggested packages: {hint}"
        )
        if runner is not None:
            runner.message(f"SteamCMD cannot run: missing {problem.missing_loader}")
        show_warning(
            title=self.translate(
                "SteamcmdInterface", "SteamCMD cannot run on this system"
            ),
            text=self.translate(
                "SteamcmdInterface",
                "SteamCMD is installed but cannot be executed on this system.",
            ),
            information=self.translate(
                "SteamcmdInterface",
                "The SteamCMD binary needs a 32-bit system library that is not"
                " installed:<br><b>{loader}</b><br><br>Install the 32-bit"
                " runtime for your distribution, usually:<br><b>{hint}</b>",
            ).format(loader=problem.missing_loader, hint=hint),
            details=self.translate(
                "SteamcmdInterface", "SteamCMD binary: {binary}"
            ).format(binary=problem.binary),
        )
        return False

    def setup_steamcmd(
        self, symlink_source_path: str, reinstall: bool, runner: RunnerPanel
    ) -> None:
        installed = None
        if reinstall:
            runner.message("Existing steamcmd installation found!")
            runner.message(
                f"Deleting existing installation from: {self.steamcmd_install_path}"
            )
            shutil.rmtree(
                self.steamcmd_install_path,
                ignore_errors=False,
                onerror=handle_remove_read_only,
            )
            os.makedirs(self.steamcmd_install_path)
        if not self.check_for_steamcmd(prefix=self.steamcmd_prefix):
            try:
                runner.message(
                    f"Downloading & extracting steamcmd release from: {self.steamcmd_url}"
                )
                if ".zip" in self.steamcmd_url:
                    with ZipFile(
                        BytesIO(http.get(self.steamcmd_url).content)
                    ) as zipobj:
                        zipobj.extractall(self.steamcmd_install_path)
                    runner.message("Installation completed")
                    installed = True
                elif ".tar.gz" in self.steamcmd_url:
                    with (
                        http.get(self.steamcmd_url, stream=True) as rx,
                        tarfile.open(
                            fileobj=BytesIO(rx.content), mode="r:gz"
                        ) as tarobj,
                    ):
                        tarobj.extractall(self.steamcmd_install_path)
                    runner.message("Installation completed")
                    installed = True
            except Exception as e:
                runner.message("Installation failed")
                show_fatal_error(
                    "SteamcmdInterface",
                    f"Failed to download steamcmd for {self.system}",
                    "Did the file/url change?<br>Does your environment have access to the internet?",
                    details=f"Error: {type(e).__name__}: {e!s}",
                )
        else:
            runner.message("SteamCMD already installed...")
            show_warning(
                "SteamcmdInterface",
                f"A steamcmd runner already exists at: {self.steamcmd}",
            )
            answer = show_dialogue_conditional(
                "Reinstall?",
                "Would you like to reinstall SteamCMD?",
                f"Existing install: {self.steamcmd_install_path}",
            )
            if answer == QMessageBox.StandardButton.Yes:
                runner.message(f"Reinstalling SteamCMD: {self.steamcmd_install_path}")
                self.setup_steamcmd(symlink_source_path, True, runner)

        # Nothing below can work if the binary itself cannot execute, and the
        # download failure would otherwise surface as an opaque SteamCMD error.
        if not self.check_steamcmd_runnable(runner):
            return

        if installed:
            if not os.path.exists(self.steamcmd_content_path):
                os.makedirs(self.steamcmd_content_path)
                runner.message(
                    f"Workshop content path does not exist. Creating for symlinking:\n\n{self.steamcmd_content_path}\n"
                )
            symlink_destination_path = str(Path(self.steamcmd_content_path) / "294100")
            runner.message(f"Symlink source : {symlink_source_path}")
            runner.message(f"Symlink destination: {symlink_destination_path}")
            if symlink.is_junction_or_link(
                symlink_destination_path
            ):  # Symlink/junction exists
                runner.message(
                    f"Symlink destination already exists! Please remove existing destination:\n\n{symlink_destination_path}\n"
                )
                answer = show_dialogue_conditional(
                    self.translate("SteamcmdInterface", "Re-create Symlink?"),
                    self.translate(
                        "SteamcmdInterface",
                        "An existing symlink already exists. Would you like to delete and re-create the symlink?",
                    ),
                    self.translate(
                        "SteamcmdInterface",
                        "The symlink makes SteamCMD download mods to the local mods folder"
                        + " and is required for SteamCMD mod downloads to work correctly.",
                    ),
                    self.translate(
                        "SteamcmdInterface",
                        "Existing symlink: {symlink_destination_path}<br><br>New symlink:<br>[{symlink_source_path}] -> ",
                    ).format(
                        symlink_source_path=symlink_source_path,
                        symlink_destination_path=symlink_destination_path,
                    )
                    + symlink_destination_path,
                )
                if answer == QMessageBox.StandardButton.Yes:  # Re-create symlink
                    self.setup = self.create_symlink(
                        symlink_source_path, symlink_destination_path, runner=runner
                    )
            elif os.path.exists(
                symlink_destination_path
            ):  # A dir exists (not a symlink/junction)
                runner.message(
                    f"Symlink destination already exists! Please remove existing destination:\n\n{symlink_destination_path}\n"
                )
                answer = show_dialogue_conditional(
                    self.translate("SteamcmdInterface", "Re-create Symlink?"),
                    self.translate(
                        "SteamcmdInterface",
                        "The symlink destination path already exists."
                        " Would you like to remove the existing destination and create a new symlink in it's place?",
                    ),
                    self.translate(
                        "SteamcmdInterface",
                        "The symlink makes SteamCMD download mods to the local mods folder"
                        + " and is required for SteamCMD mod downloads to work correctly.",
                    ),
                    self.translate(
                        "SteamcmdInterface",
                        "Existing destination: {symlink_destination_path}<br><br>New symlink:<br>[{symlink_source_path}] -> ",
                    ).format(
                        symlink_source_path=symlink_source_path,
                        symlink_destination_path=symlink_destination_path,
                    )
                    + symlink_destination_path,
                )
                if (
                    answer == QMessageBox.StandardButton.Yes
                ):  # Re-create symlink/junction
                    self.setup = self.create_symlink(
                        symlink_source_path, symlink_destination_path, runner=runner
                    )
            else:  # Symlink/junction does not exist
                answer = show_dialogue_conditional(
                    self.translate("SteamcmdInterface", "Create Symlink?"),
                    self.translate(
                        "SteamcmdInterface", "Do you want to create a symlink?"
                    ),
                    self.translate(
                        "SteamcmdInterface",
                        "The symlink makes SteamCMD download mods to the local mods folder"
                        + " and is required for SteamCMD mod downloads to work correctly.",
                    ),
                    self.translate(
                        "SteamcmdInterface",
                        "New symlink:<br>[{symlink_source_path}] -> ",
                    ).format(
                        symlink_source_path=symlink_source_path,
                    )
                    + symlink_destination_path,
                )
                if answer == QMessageBox.StandardButton.Yes:
                    self.setup = self.create_symlink(
                        symlink_source_path, symlink_destination_path, runner=runner
                    )


if __name__ == "__main__":
    sys.exit()

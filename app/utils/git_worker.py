import gc
from dataclasses import replace
from pathlib import Path
from typing import Any

from loguru import logger
from PySide6.QtCore import QObject, QRunnable, QThread, Signal, Slot

from app.utils import git_utils
from app.utils.git_utils import CollectingNotificationHandler, GitOperationConfig

# Base classes and common utilities


class PushConfig:
    """Configuration class for push-related operations"""

    def __init__(
        self,
        remote_name: str = "origin",
        branch: str | None = None,
        force: bool = False,
        username: str | None = None,
        token: str | None = None,
        timeout: int = 30,  # Add timeout configuration
    ):
        self.remote_name = remote_name
        self.branch = branch
        self.force = force
        self.username = username
        self.token = token
        self.timeout = timeout


class BaseWorkerSignals(QObject):
    """Base signals for git worker threads"""

    finished = Signal(bool, str, str)  # success, message, repo_path
    progress = Signal(str)  # status message
    error = Signal(str)  # error message

    def __init__(self) -> None:
        super().__init__()


class BaseBatchSignals(QObject):
    """Base signals for batch operations"""

    finished = Signal(object)  # emits batch results

    def __init__(self) -> None:
        super().__init__()


class BatchOperationResult:
    """Base class for batch operation results"""

    def __init__(self, successful: list[Path], failed: list[tuple[Path, str]]):
        self.successful = successful
        self.failed = failed

    @property
    def total_count(self) -> int:
        return len(self.successful) + len(self.failed)

    @property
    def success_count(self) -> int:
        return len(self.successful)

    @property
    def failure_count(self) -> int:
        return len(self.failed)


def handle_worker_error(operation_name: str, repo_path: str, error: Exception) -> str:
    """Common error handling for worker operations"""
    error_msg = f"Unexpected error during {operation_name}: {error!s}"
    logger.error(f"{error_msg} in {repo_path}")
    return error_msg


def validate_repository(
    repo_path: Path, config: GitOperationConfig, operation_name: str
) -> str | None:
    """Validate repository and return error message if invalid"""
    with git_utils.git_repository(repo_path, config) as repo:
        if repo is None:
            error_msg = f"Invalid git repository for {operation_name}: {repo_path}"
            logger.warning(error_msg)
            return error_msg
    return None


def collect_errors(
    config: GitOperationConfig,
) -> tuple[GitOperationConfig, CollectingNotificationHandler]:
    """Copy a config so that the errors of one repository are collected.

    :param config: Configuration shared by the whole batch.
    :return: The copy and the handler that receives the errors.
    """
    errors = CollectingNotificationHandler()
    return replace(config, notify_errors=True, notification_handler=errors), errors


def process_batch_repository(
    repo_path: Path,
    config: GitOperationConfig,
    operation_func: Any,
    operation_name: str,
    **kwargs: Any,
) -> tuple[bool, str | None]:
    """Process a single repository in a batch operation"""
    config, errors = collect_errors(config)
    try:
        with git_utils.git_repository(repo_path, config) as repo:
            if repo is None:
                return False, errors.add_to(
                    f"Invalid git repository for {operation_name}"
                )

            result = operation_func(repo, config=config, **kwargs)
            if result.is_successful():
                return True, None
            else:
                return False, errors.add_to(str(result))

    except Exception as e:
        error_msg = str(e)
        error_lower = error_msg.lower()

        # Check for corruption indicators and attempt automatic repair
        corruption_indicators = [
            "object not found",
            "missing object",
            "bad object",
            "corrupted",
            "pack corruption",
        ]
        is_corrupted = any(
            indicator in error_lower for indicator in corruption_indicators
        )

        if is_corrupted:
            logger.warning(
                f"Detected repository corruption in {repo_path}, attempting repair"
            )
            try:
                # Attempt to repair the corrupted repository
                repo_path_str = str(repo_path)
                if git_utils._attempt_repository_repair(repo_path_str, repo=None):
                    logger.info(
                        f"Successfully repaired corrupted repository: {repo_path}"
                    )
                    # Try the operation again after repair
                    config, errors = collect_errors(config)
                    try:
                        with git_utils.git_repository(repo_path, config) as repo:
                            if repo is not None:
                                result = operation_func(repo, config=config, **kwargs)
                                if result.is_successful():
                                    return True, None
                                else:
                                    return (
                                        False,
                                        errors.add_to(
                                            f"Operation failed after repair: {result}"
                                        ),
                                    )
                    except Exception as retry_e:
                        logger.error(f"Failed {operation_name} after repair: {retry_e}")
                        return (
                            False,
                            f"Failed {operation_name} after repair: {retry_e!s}",
                        )
                else:
                    logger.error(f"Failed to repair corrupted repository: {repo_path}")
                    return False, f"Corrupted repository - repair failed: {error_msg}"
            except Exception as repair_e:
                logger.error(f"Exception during corruption repair: {repair_e}")
                return False, f"Corruption repair failed: {repair_e!s}"
        else:
            logger.error(f"Failed {operation_name} {repo_path}: {error_msg}")
            return False, error_msg

    # This should never be reached, but added to satisfy linter
    return False, "Unknown error"


class BaseBatchWorker(QRunnable):
    """Base class for batch git operations"""

    def __init__(
        self, repos_paths: list[Path], config: GitOperationConfig | None = None
    ):
        super().__init__()
        self.repos_paths = repos_paths
        # Report failures through the finished signal. Only the GUI thread can show dialogs.
        self.config = (
            replace(config, notify_errors=False)
            if config is not None
            else GitOperationConfig.create_silent()
        )
        self.signals = BaseBatchSignals()

    def execute_batch_operation(
        self, operation_func: Any, operation_name: str, result_class: Any, **kwargs: Any
    ) -> None:
        """Execute batch operation with common logic"""
        successful: list[Path] = []
        failed: list[tuple[Path, str]] = []

        for repo_path in self.repos_paths:
            success, error_msg = process_batch_repository(
                repo_path, self.config, operation_func, operation_name, **kwargs
            )

            if success:
                successful.append(repo_path)
            else:
                failed.append((repo_path, error_msg or "Unknown error"))

        results = result_class(successful=successful, failed=failed)
        self.signals.finished.emit(results)


class BaseGitWorker(QThread):
    """Base class for single git operations"""

    # Common signals
    finished = Signal(bool, str, str)  # success, message, repo_path
    progress = Signal(str)  # status message
    error = Signal(str)  # error message

    def __init__(self, repo_path: str | Path, config: GitOperationConfig | None = None):
        super().__init__()
        self.repo_path = repo_path
        # Create config with reasonable timeouts
        self.config = config or GitOperationConfig.create_with_timeout(
            fetch_timeout=30, connection_timeout=10
        )
        self._is_cancelled = False

    def cancel(self) -> None:
        """Cancel the operation"""
        self._is_cancelled = True
        self.requestInterruption()

    def emit_progress(self, message: str) -> None:
        """Emit progress message"""
        if not self._is_cancelled:
            self.progress.emit(message)

    def emit_success(self, message: str) -> None:
        """Emit success result"""
        if not self._is_cancelled:
            logger.info(message)
            self.finished.emit(True, message, str(self.repo_path))

    def emit_error(self, message: str) -> None:
        """Emit error result"""
        if not self._is_cancelled:
            logger.error(message)
            self.error.emit(message)
            self.finished.emit(False, message, str(self.repo_path))

    def handle_exception(self, operation_name: str, e: Exception) -> None:
        """Handle exceptions with common error handling"""
        if not self._is_cancelled:
            error_msg = handle_worker_error(operation_name, str(self.repo_path), e)
            self.error.emit(error_msg)
            self.finished.emit(False, error_msg, str(self.repo_path))


class GitCloneWorker(BaseGitWorker):
    """Worker thread for git clone operations"""

    def __init__(
        self,
        repo_url: str,
        repo_path: str | Path,
        checkout_branch: str | None = None,
        depth: int = 1,
        force: bool = False,
        config: GitOperationConfig | None = None,
    ):
        super().__init__(repo_path, config)
        self.repo_url = repo_url
        self.checkout_branch = checkout_branch
        self.depth = depth
        self.force = force

    def run(self) -> None:
        """Execute the git clone operation in background"""
        repo: Any | None = None  # Initialize repo to None
        try:
            logger.info(
                f"Starting git clone in thread: {self.repo_url} to {self.repo_path}"
            )

            if self.isInterruptionRequested():
                return

            self.emit_progress(f"Cloning repository: {self.repo_url}")

            repo, result = git_utils.git_clone(
                repo_url=self.repo_url,
                repo_path=self.repo_path,
                checkout_branch=self.checkout_branch,
                depth=self.depth,
                force=self.force,
                config=self.config,
            )

            if self.isInterruptionRequested():
                return

            if result.is_successful():
                self.emit_success(
                    f"Repository cloned successfully to: {self.repo_path}"
                )
            else:
                self.emit_error(f"Clone failed: {result}")

        except Exception as e:
            if not self.isInterruptionRequested():
                self.handle_exception("clone", e)
        finally:
            if repo is not None:
                git_utils.git_cleanup(repo)
                try:
                    gc.collect()
                except Exception:  # noqa: S110
                    pass


class GitPushWorker(BaseGitWorker):
    """Worker thread for git push operations"""

    def __init__(
        self,
        repo_path: str | Path,
        push_config: PushConfig | None = None,
        config: GitOperationConfig | None = None,
    ):
        super().__init__(repo_path, config)
        push_config = push_config or PushConfig()
        self.remote_name = push_config.remote_name
        self.branch = push_config.branch
        self.force = push_config.force
        self.username = push_config.username
        self.token = push_config.token

    def run(self) -> None:
        """Execute the git push operation in background"""
        try:
            logger.info(f"Starting git push in thread for: {self.repo_path}")

            if self.isInterruptionRequested():
                return

            self.emit_progress(f"Pushing changes from: {self.repo_path}")

            with git_utils.git_repository(self.repo_path, self.config) as repo:
                if repo is None:
                    self.emit_error(f"Invalid git repository: {self.repo_path}")
                    return

                if self.isInterruptionRequested():
                    return

                result = git_utils.git_push(
                    repo=repo,
                    remote_name=self.remote_name,
                    branch=self.branch,
                    force=self.force,
                    config=self.config,
                    username=self.username,
                    token=self.token,
                )

                if self.isInterruptionRequested():
                    return

                if result.is_successful():
                    self.emit_success(
                        f"Changes pushed successfully from: {self.repo_path}"
                    )
                else:
                    self.emit_error(f"Push failed: {result}")

        except Exception as e:
            if not self.isInterruptionRequested():
                self.handle_exception("push", e)


class GitStageCommitWorker(BaseGitWorker):
    """Worker thread for git stage and commit operations"""

    def __init__(
        self,
        repo_path: str | Path,
        commit_message: str,
        paths: list[str] | None = None,
        all: bool = False,
        config: GitOperationConfig | None = None,
    ):
        super().__init__(repo_path, config)
        self.commit_message = commit_message
        self.paths = paths or []
        self.all = all

    def run(self) -> None:
        """Execute the git stage and commit operation in background"""
        try:
            logger.info(
                f"Starting git stage and commit in thread for: {self.repo_path}"
            )

            if self.isInterruptionRequested():
                return

            self.emit_progress(f"Staging and committing changes in: {self.repo_path}")

            with git_utils.git_repository(self.repo_path, self.config) as repo:
                if repo is None:
                    self.emit_error(f"Invalid git repository: {self.repo_path}")
                    return

                if self.isInterruptionRequested():
                    return

                result = git_utils.git_stage_commit(
                    repo=repo,
                    message=self.commit_message,
                    paths=self.paths,
                    all=self.all,
                    config=self.config,
                )

                if self.isInterruptionRequested():
                    return

                if result.is_successful():
                    self.emit_success(
                        f"Changes staged and committed successfully in: {self.repo_path}"
                    )
                else:
                    self.emit_error(f"Stage and commit failed: {result}")

        except Exception as e:
            if not self.isInterruptionRequested():
                self.handle_exception("stage and commit", e)


def check_repository_updates(
    repo_path: Path, config: GitOperationConfig
) -> tuple[bool, list[str] | None, str | None]:
    """Check updates for a single repository"""
    config, errors = collect_errors(config)
    try:
        with git_utils.git_repository(repo_path, config) as repo:
            if repo is None:
                if errors.errors:
                    return False, None, errors.add_to("Failed to open the repository")
                return False, None, "Invalid git repository"

            walker = git_utils.git_check_updates(repo, config)
            if walker is not None:
                commit_msgs = [commit.message for commit in walker]
                return True, commit_msgs, None
            elif errors.errors:
                return False, None, errors.add_to("Failed to check for updates")
            else:
                return True, [], None  # No updates found

    except Exception as e:
        error_msg = str(e)
        logger.error(f"Error checking updates for {repo_path}: {error_msg}")
        return False, None, error_msg


class GitCheckResults:
    """Data structure to hold check-updates results."""

    def __init__(
        self,
        updates: dict[Path, list[str]],
        invalid_paths: list[Path],
        error: dict[Path, str],
    ):
        self.updates = updates  # {repo_path: [commit messages]}
        self.invalid_paths = invalid_paths  # paths that were not valid repos
        self.errors = error  # {repo_path: error message}


class GitCheckUpdatesWorker(BaseBatchWorker):
    """Worker to check multiple git repositories for updates in parallel."""

    @Slot()
    def run(self) -> None:
        """
        Iterate all repos_paths concurrently and collect update messages.
        Emits GitCheckResults when done.
        """
        updates: dict[Path, list[str]] = {}
        invalid_paths: list[Path] = []
        errors: dict[Path, str] = {}

        for repo_path in self.repos_paths:
            success, commit_msgs, error_msg = check_repository_updates(
                repo_path, self.config
            )

            if not success:
                if "Invalid git repository" in (error_msg or ""):
                    invalid_paths.append(repo_path)
                else:
                    errors[repo_path] = error_msg or "Unknown error"
            elif commit_msgs:  # Only add if there are actual updates
                updates[repo_path] = commit_msgs

        results = GitCheckResults(
            updates=updates, invalid_paths=invalid_paths, error=errors
        )
        self.signals.finished.emit(results)


class GitBatchUpdateResults(BatchOperationResult):
    """Data structure to hold batch update (pull) results."""

    def __init__(
        self,
        successful: list[Path],
        failed: list[tuple[Path, str]],
        commit_info: dict[str, str],
    ):
        super().__init__(successful, failed)
        self.commit_info = commit_info


class GitBatchUpdateWorker(BaseBatchWorker):
    """Worker to pull (update) multiple git repositories in parallel."""

    @Slot()
    def run(self) -> None:
        """Pull updates for each repository, collect successes and failures."""
        successful: list[Path] = []
        failed: list[tuple[Path, str]] = []
        commit_info: dict[str, str] = {}

        for repo_path in self.repos_paths:
            success, error_msg = process_batch_repository(
                repo_path, self.config, git_utils.git_pull, "pull"
            )

            if success:
                successful.append(repo_path)
                commit_success, latest_commit, _commit_error = (
                    git_utils.get_repository_latest_commit(repo_path, self.config)
                )
                if commit_success and latest_commit:
                    commit_info[str(repo_path)] = latest_commit
                else:
                    commit_info[str(repo_path)] = "Latest commit info unavailable"
            else:
                failed.append((repo_path, error_msg or "Unknown error"))

        results = GitBatchUpdateResults(
            successful=successful, failed=failed, commit_info=commit_info
        )
        self.signals.finished.emit(results)


class GitBatchPushResults(BatchOperationResult):
    """Data structure to hold batch push results."""


class GitBatchPushWorker(BaseBatchWorker):
    """Worker to push multiple git repositories in parallel."""

    def __init__(
        self,
        repos_paths: list[Path],
        push_config: PushConfig | None = None,
        config: GitOperationConfig | None = None,
    ):
        super().__init__(repos_paths, config)
        push_config = push_config or PushConfig()
        self.remote_name = push_config.remote_name
        self.branch = push_config.branch
        self.force = push_config.force
        self.username = push_config.username
        self.token = push_config.token

    @Slot()
    def run(self) -> None:
        """Push updates for each repository, collect successes and failures."""
        self.execute_batch_operation(
            git_utils.git_push,
            "push",
            GitBatchPushResults,
            remote_name=self.remote_name,
            branch=self.branch,
            force=self.force,
            username=self.username,
            token=self.token,
        )

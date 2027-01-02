import functools
import json
import platform
import tempfile
from collections.abc import Callable
from pathlib import Path
from typing import Any, cast
from unittest.mock import MagicMock, patch

import pytest

from app.services.path_autodetect_service import PathAutodetectService
from app.utils.generic import get_executable_path


def _vdf_escape(path: Path) -> str:
    """Escape backslashes for VDF format (matches real Steam VDF files on Windows)."""
    return str(path).replace("\\", "\\\\")


def _setup_steam_root(tmp_path: Path, subdir: str) -> Path:
    """Create a fake Steam root with steamapps dir at the given subdir under tmp_path."""
    steam_root = tmp_path / subdir
    steam_root.mkdir(parents=True)
    (steam_root / "steamapps" / "common" / "RimWorld").mkdir(parents=True)
    (steam_root / "steamapps" / "workshop" / "content" / "294100").mkdir(parents=True)
    return steam_root


def _make_service() -> PathAutodetectService:
    """Create a PathAutodetectService (no __init__ setup needed)."""
    return PathAutodetectService()


def require_symlinks() -> Callable[..., Any]:
    """Decorator skipping tests when symlink creation is unavailable.

    Windows requires elevated privileges or Developer Mode to create symlinks,
    so this skips rather than failing in environments that forbid it.
    """

    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> None:
            try:
                with tempfile.TemporaryDirectory() as tmpdir:
                    link = Path(tmpdir) / "link"
                    target = Path(tmpdir) / "target"
                    link.symlink_to(target)
            except (OSError, NotImplementedError) as exc:
                pytest.skip(f"symlinks unsupported on this platform: {exc}")
            else:
                func(*args, **kwargs)

        return cast(Callable[..., Any], wrapper)

    return decorator


class TestFindSteamRoot:
    """Tests for PathAutodetectService._find_steam_root()."""

    def test_returns_first_valid_candidate_with_steamapps(self, tmp_path: Path) -> None:
        candidate = tmp_path / ".steam" / "steam"
        candidate.mkdir(parents=True)
        (candidate / "steamapps").mkdir()

        result = _make_service()._find_steam_root([candidate])
        assert result == candidate

    def test_returns_first_valid_candidate_with_vdf(self, tmp_path: Path) -> None:
        candidate = tmp_path / ".steam" / "steam"
        (candidate / "config").mkdir(parents=True)
        (candidate / "config" / "libraryfolders.vdf").touch()

        result = _make_service()._find_steam_root([candidate])
        assert result == candidate

    def test_skips_nonexistent_candidates(self, tmp_path: Path) -> None:
        nonexistent = tmp_path / "does_not_exist"
        valid = tmp_path / "valid_steam"
        valid.mkdir()
        (valid / "steamapps").mkdir()

        result = _make_service()._find_steam_root([nonexistent, valid])
        assert result == valid

    def test_skips_candidates_without_steamapps_or_vdf(self, tmp_path: Path) -> None:
        empty_dir = tmp_path / "empty"
        empty_dir.mkdir()

        result = _make_service()._find_steam_root([empty_dir])
        assert result is None

    def test_returns_none_when_no_candidates_match(self, tmp_path: Path) -> None:
        result = _make_service()._find_steam_root([tmp_path / "a", tmp_path / "b"])
        assert result is None

    def test_respects_priority_order(self, tmp_path: Path) -> None:
        first = tmp_path / "first"
        first.mkdir()
        (first / "steamapps").mkdir()

        second = tmp_path / "second"
        second.mkdir()
        (second / "steamapps").mkdir()

        result = _make_service()._find_steam_root([first, second])
        assert result == first

    def test_returns_none_for_empty_list(self) -> None:
        result = _make_service()._find_steam_root([])
        assert result is None


class TestGetLinuxPaths:
    """Tests for PathAutodetectService.get_linux_paths()."""

    _UNITY_CONFIG = ".config/unity3d/Ludeon Studios/RimWorld by Ludeon Studios/Config"
    _PROTON_CONFIG = (
        "steamapps/compatdata/294100/pfx/drive_c/users/steamuser/AppData/LocalLow/"
        "Ludeon Studios/RimWorld by Ludeon Studios/Config"
    )

    def _call(self) -> tuple[Path, Path, Path]:
        return _make_service().get_linux_paths()

    def test_debian_installation_path(self, tmp_path: Path) -> None:
        steam_root = _setup_steam_root(tmp_path, ".steam/debian-installation")

        with patch("pathlib.Path.home", return_value=tmp_path):
            result = self._call()

        assert result[0] == steam_root / "steamapps" / "common" / "RimWorld"
        assert result[2] == steam_root / "steamapps" / "workshop" / "content" / "294100"

    def test_native_steam_path(self, tmp_path: Path) -> None:
        steam_root = _setup_steam_root(tmp_path, ".steam/steam")

        with patch("pathlib.Path.home", return_value=tmp_path):
            result = self._call()

        assert result[0] == steam_root / "steamapps" / "common" / "RimWorld"

    def test_local_share_path(self, tmp_path: Path) -> None:
        steam_root = _setup_steam_root(tmp_path, ".local/share/Steam")

        with patch("pathlib.Path.home", return_value=tmp_path):
            result = self._call()

        assert result[0] == steam_root / "steamapps" / "common" / "RimWorld"

    def test_flatpak_path(self, tmp_path: Path) -> None:
        steam_root = _setup_steam_root(
            tmp_path,
            ".var/app/com.valvesoftware.Steam/.local/share/Steam",
        )

        with patch("pathlib.Path.home", return_value=tmp_path):
            result = self._call()

        assert result[0] == steam_root / "steamapps" / "common" / "RimWorld"

    def test_snap_path(self, tmp_path: Path) -> None:
        steam_root = _setup_steam_root(tmp_path, "snap/steam/common/.local/share/Steam")
        snap_config = tmp_path / "snap/steam/common" / self._UNITY_CONFIG
        snap_config.mkdir(parents=True)

        with patch("pathlib.Path.home", return_value=tmp_path):
            result = self._call()

        assert result[0] == steam_root / "steamapps" / "common" / "RimWorld"
        assert result[1] == snap_config
        assert result[2] == steam_root / "steamapps" / "workshop" / "content" / "294100"

    def test_snap_without_snap_config_uses_native_config(self, tmp_path: Path) -> None:
        _setup_steam_root(tmp_path, "snap/steam/common/.local/share/Steam")

        with patch("pathlib.Path.home", return_value=tmp_path):
            result = self._call()

        assert result[1] == tmp_path / self._UNITY_CONFIG

    def test_native_steam_ignores_snap_config(self, tmp_path: Path) -> None:
        _setup_steam_root(tmp_path, ".steam/steam")
        (tmp_path / "snap/steam/common" / self._UNITY_CONFIG).mkdir(parents=True)

        with patch("pathlib.Path.home", return_value=tmp_path):
            result = self._call()

        assert result[1] == tmp_path / self._UNITY_CONFIG

    def test_vdf_finds_rimworld_in_secondary_library(self, tmp_path: Path) -> None:
        steam_root = tmp_path / ".steam" / "steam"
        steam_root.mkdir(parents=True)
        (steam_root / "steamapps").mkdir()

        secondary_lib = tmp_path / "games" / "SteamLibrary"
        (secondary_lib / "steamapps" / "common" / "RimWorld").mkdir(parents=True)
        (secondary_lib / "steamapps" / "workshop" / "content" / "294100").mkdir(
            parents=True
        )

        vdf_dir = steam_root / "config"
        vdf_dir.mkdir(parents=True)
        vdf_content = f'"libraryfolders"\n{{\n    "0"\n    {{\n        "path"    "{_vdf_escape(steam_root)}"\n        "apps"\n        {{\n        }}\n    }}\n    "1"\n    {{\n        "path"    "{_vdf_escape(secondary_lib)}"\n        "apps"\n        {{\n            "294100"    "1234567890"\n        }}\n    }}\n}}\n'
        (vdf_dir / "libraryfolders.vdf").write_text(vdf_content)

        with patch("pathlib.Path.home", return_value=tmp_path):
            result = self._call()

        assert result[0] == secondary_lib / "steamapps" / "common" / "RimWorld"
        assert (
            result[2] == secondary_lib / "steamapps" / "workshop" / "content" / "294100"
        )

    def test_proton_config_takes_priority(self, tmp_path: Path) -> None:
        steam_root = _setup_steam_root(tmp_path, ".steam/steam")
        proton_config = (
            steam_root
            / "steamapps"
            / "compatdata"
            / "294100"
            / "pfx"
            / "drive_c"
            / "users"
            / "steamuser"
            / "AppData"
            / "LocalLow"
            / "Ludeon Studios"
            / "RimWorld by Ludeon Studios"
            / "Config"
        )
        proton_config.mkdir(parents=True)

        with patch("pathlib.Path.home", return_value=tmp_path):
            result = self._call()

        assert result[1] == proton_config

    def test_proton_config_in_secondary_library(self, tmp_path: Path) -> None:
        steam_root = _setup_steam_root(tmp_path, ".steam/steam")
        library = _setup_steam_root(tmp_path, "games/SteamLibrary")
        (steam_root / self._PROTON_CONFIG).mkdir(parents=True)
        (library / self._PROTON_CONFIG).mkdir(parents=True)
        (library / "steamapps/common/RimWorld/RimWorldWin64.exe").touch()

        with (
            patch("pathlib.Path.home", return_value=tmp_path),
            patch(
                "app.services.path_autodetect_service.find_steam_rimworld",
                return_value=str(library / "steamapps/common/RimWorld"),
            ),
        ):
            result = self._call()

        assert result[1] == library / self._PROTON_CONFIG

    @pytest.mark.parametrize(
        ("executable_name", "uses_proton"),
        [("RimWorldLinux", False), ("RimWorldWin64.exe", True)],
    )
    def test_proton_config_depends_on_installed_build(
        self, tmp_path: Path, executable_name: str, uses_proton: bool
    ) -> None:
        steam_root = _setup_steam_root(tmp_path, ".steam/steam")
        (steam_root / self._PROTON_CONFIG).mkdir(parents=True)
        executable = steam_root / "steamapps/common/RimWorld" / executable_name
        executable.touch()
        executable.chmod(0o755)

        with (
            patch("pathlib.Path.home", return_value=tmp_path),
            patch("app.services.game_layout_service.os.access", return_value=True),
        ):
            result = self._call()

        expected = (
            steam_root / self._PROTON_CONFIG
            if uses_proton
            else tmp_path / self._UNITY_CONFIG
        )
        assert result[1] == expected

    def test_native_config_when_no_proton(self, tmp_path: Path) -> None:
        _setup_steam_root(tmp_path, ".steam/steam")
        native_config = (
            tmp_path
            / ".config"
            / "unity3d"
            / "Ludeon Studios"
            / "RimWorld by Ludeon Studios"
            / "Config"
        )

        with patch("pathlib.Path.home", return_value=tmp_path):
            result = self._call()

        assert result[1] == native_config

    def test_no_steam_root_returns_fallback_paths(self, tmp_path: Path) -> None:
        with patch("pathlib.Path.home", return_value=tmp_path):
            result = self._call()

        assert "steamapps" in str(result[0])
        assert "Config" in str(result[1])
        assert "294100" in str(result[2])

    def test_priority_debian_over_native(self, tmp_path: Path) -> None:
        debian_root = _setup_steam_root(tmp_path, ".steam/debian-installation")
        _setup_steam_root(tmp_path, ".steam/steam")

        with patch("pathlib.Path.home", return_value=tmp_path):
            result = self._call()

        assert result[0] == debian_root / "steamapps" / "common" / "RimWorld"


class TestGetDarwinPaths:
    """Tests for PathAutodetectService.get_darwin_paths().

    Note: macOS uses "Rimworld" (lowercase w) in hardcoded fallback paths,
    while VDF parsing returns "RimWorld" (capital W). This is fine because
    macOS has a case-insensitive filesystem by default. Tests assert the
    exact casing each code path produces.
    """

    def _call(self) -> tuple[Path, Path, Path]:
        return _make_service().get_darwin_paths()

    @staticmethod
    def _make_darwin_steam_root(tmp_path: Path) -> Path:
        """Create a minimal macOS Steam root directory tree."""
        steam_root = tmp_path / "Library" / "Application Support" / "Steam"
        steam_root.mkdir(parents=True)
        (steam_root / "steamapps").mkdir()
        return steam_root

    def test_vdf_based_detection(self, tmp_path: Path) -> None:
        steam_root = self._make_darwin_steam_root(tmp_path)
        (steam_root / "steamapps" / "common" / "RimWorld" / "RimworldMac.app").mkdir(
            parents=True
        )
        (steam_root / "steamapps" / "workshop" / "content" / "294100").mkdir(
            parents=True
        )
        vdf_dir = steam_root / "config"
        vdf_dir.mkdir(parents=True)
        vdf_content = f'"libraryfolders"\n{{\n    "0"\n    {{\n        "path"    "{_vdf_escape(steam_root)}"\n        "apps"\n        {{\n            "294100"    "1234567890"\n        }}\n    }}\n}}\n'
        (vdf_dir / "libraryfolders.vdf").write_text(vdf_content)

        with patch("pathlib.Path.home", return_value=tmp_path):
            result = self._call()

        # VDF returns "RimWorld" (capital W)
        assert (
            result[0]
            == steam_root / "steamapps" / "common" / "RimWorld" / "RimworldMac.app"
        )

    def test_fallback_when_no_vdf(self, tmp_path: Path) -> None:
        steam_root = self._make_darwin_steam_root(tmp_path)
        service = _make_service()

        with (
            patch("pathlib.Path.home", return_value=tmp_path),
            patch.object(service, "_macos_game_app_roots", return_value=()),
        ):
            result = service.get_darwin_paths()

        # Fallback uses canonical "RimWorld" casing when no .app bundle found on disk
        expected_game = (
            steam_root / "steamapps" / "common" / "RimWorld" / "RimWorldMac.app"
        )
        assert result[0] == expected_game

    def test_config_folder_unchanged(self, tmp_path: Path) -> None:
        self._make_darwin_steam_root(tmp_path)

        with patch("pathlib.Path.home", return_value=tmp_path):
            result = self._call()

        expected_config = (
            tmp_path / "Library" / "Application Support" / "Rimworld" / "Config"
        )
        assert result[1] == expected_config

    def test_workshop_folder_derived_from_game(self, tmp_path: Path) -> None:
        self._make_darwin_steam_root(tmp_path)

        with patch("pathlib.Path.home", return_value=tmp_path):
            result = self._call()

        assert result[2].parts[-3:] == ("workshop", "content", "294100")

    def test_no_steam_root_returns_hardcoded_paths(self, tmp_path: Path) -> None:
        service = _make_service()

        with (
            patch("pathlib.Path.home", return_value=tmp_path),
            patch.object(service, "_macos_game_app_roots", return_value=()),
        ):
            result = service.get_darwin_paths()

        assert "RimWorldMac.app" in str(result[0])
        assert "Config" in str(result[1])
        assert "294100" in str(result[2])


class TestSnapWarning:
    """Tests for Snap detection via PathAutodetectService.detected_steam_root."""

    def test_snap_steam_root_detected(self, tmp_path: Path) -> None:
        _setup_steam_root(tmp_path, "snap/steam/common/.local/share/Steam")
        service = _make_service()

        with patch("pathlib.Path.home", return_value=tmp_path):
            service.get_linux_paths()

        assert service.detected_steam_root is not None
        assert "snap" in service.detected_steam_root.parts

    def test_native_steam_root_not_flagged(self, tmp_path: Path) -> None:
        _setup_steam_root(tmp_path, ".steam/steam")
        service = _make_service()

        with patch("pathlib.Path.home", return_value=tmp_path):
            service.get_linux_paths()

        assert service.detected_steam_root is not None
        assert "snap" not in service.detected_steam_root.parts

    def test_no_steam_root_not_flagged(self, tmp_path: Path) -> None:
        service = _make_service()

        with patch("pathlib.Path.home", return_value=tmp_path):
            service.get_linux_paths()

        assert service.detected_steam_root is None


class TestVdfEdgeCases:
    """Tests for VDF parsing edge cases in path autodetection."""

    def _call_linux(self) -> tuple[Path, Path, Path]:
        return _make_service().get_linux_paths()

    def test_malformed_vdf_falls_back_to_default(self, tmp_path: Path) -> None:
        steam_root = tmp_path / ".steam" / "steam"
        steam_root.mkdir(parents=True)
        (steam_root / "steamapps").mkdir()
        vdf_dir = steam_root / "config"
        vdf_dir.mkdir()
        (vdf_dir / "libraryfolders.vdf").write_text("this is not valid vdf {{{")

        with patch("pathlib.Path.home", return_value=tmp_path):
            result = self._call_linux()

        assert result[0] == steam_root / "steamapps" / "common" / "RimWorld"
        assert result[2] == steam_root / "steamapps" / "workshop" / "content" / "294100"

    def test_vdf_without_rimworld_falls_back(self, tmp_path: Path) -> None:
        steam_root = tmp_path / ".steam" / "steam"
        steam_root.mkdir(parents=True)
        (steam_root / "steamapps").mkdir()
        vdf_dir = steam_root / "config"
        vdf_dir.mkdir()
        vdf_content = (
            '"libraryfolders"\n'
            "{\n"
            '    "0"\n'
            "    {\n"
            f'        "path"    "{_vdf_escape(steam_root)}"\n'
            '        "apps"\n'
            "        {\n"
            '            "730"    "12345"\n'
            "        }\n"
            "    }\n"
            "}\n"
        )
        (vdf_dir / "libraryfolders.vdf").write_text(vdf_content)

        with patch("pathlib.Path.home", return_value=tmp_path):
            result = self._call_linux()

        assert result[0] == steam_root / "steamapps" / "common" / "RimWorld"


class TestLooksLikeRimworldDir:
    """Tests for PathAutodetectService._looks_like_rimworld_dir()."""

    def test_accepts_parsable_version_txt(self, tmp_path: Path) -> None:
        game_dir = tmp_path / "game"
        game_dir.mkdir()
        (game_dir / "Version.txt").write_text("1.6.4871 rev573\n")

        assert _make_service()._looks_like_rimworld_dir(game_dir)

    def test_rejects_unparsable_version_txt(self, tmp_path: Path) -> None:
        game_dir = tmp_path / "game"
        game_dir.mkdir()
        (game_dir / "Version.txt").write_text("not a version\n")

        assert not _make_service()._looks_like_rimworld_dir(game_dir)

    def test_accepts_known_executable(self, tmp_path: Path) -> None:
        game_dir = tmp_path / "game"
        game_dir.mkdir()
        (game_dir / "RimWorldLinux64").write_bytes(b"\x7fELF")

        assert _make_service()._looks_like_rimworld_dir(game_dir)

    def test_rejects_lookalike_folder_without_markers(self, tmp_path: Path) -> None:
        game_dir = tmp_path / "RimWorld"
        game_dir.mkdir()
        (game_dir / "readme.txt").write_text("hello")

        assert not _make_service()._looks_like_rimworld_dir(game_dir)

    def test_rejects_missing_directory(self, tmp_path: Path) -> None:
        assert not _make_service()._looks_like_rimworld_dir(tmp_path / "missing")

    @require_symlinks()
    def test_rejects_symlinked_directory(self, tmp_path: Path) -> None:
        real_dir = tmp_path / "real"
        real_dir.mkdir()
        (real_dir / "Version.txt").write_text("1.6.4871 rev573\n")
        link = tmp_path / "link"
        link.symlink_to(real_dir)

        assert not _make_service()._looks_like_rimworld_dir(link)

    def test_version_file_read_error_is_not_fatal(self, tmp_path: Path) -> None:
        game_dir = tmp_path / "game"
        game_dir.mkdir()
        (game_dir / "Version.txt").touch()

        with patch.object(Path, "open", side_effect=OSError("unreadable")):
            result = _make_service()._has_parsable_version_file(game_dir)

        assert result is False


class TestIterShallowDirs:
    """Tests for PathAutodetectService._iter_shallow_dirs()."""

    def test_yields_children_up_to_max_depth(self, tmp_path: Path) -> None:
        (tmp_path / "a" / "b" / "c").mkdir(parents=True)
        (tmp_path / "d").mkdir()

        found = sorted(p.name for p in _make_service()._iter_shallow_dirs(tmp_path, 2))

        # "c" sits at depth 3 and is not yielded
        assert found == ["a", "b", "d"]

    def test_skips_hidden_entries(self, tmp_path: Path) -> None:
        (tmp_path / ".hidden").mkdir()
        (tmp_path / "visible").mkdir()

        found = [p.name for p in _make_service()._iter_shallow_dirs(tmp_path, 1)]

        assert found == ["visible"]

    @require_symlinks()
    def test_skips_symlinked_dirs_without_following(self, tmp_path: Path) -> None:
        outside_target = tmp_path / "outside" / "target"
        outside_target.mkdir(parents=True)
        games_root = tmp_path / "Games"
        (games_root / "real").mkdir(parents=True)
        (games_root / "link").symlink_to(outside_target)

        found = [p.name for p in _make_service()._iter_shallow_dirs(games_root, 2)]

        assert found == ["real"]

    def test_missing_root_yields_nothing(self, tmp_path: Path) -> None:
        assert list(_make_service()._iter_shallow_dirs(tmp_path / "nope", 2)) == []

    def test_unreadable_directory_entry_is_skipped(self, tmp_path: Path) -> None:
        broken_entry = MagicMock()
        broken_entry.name = "broken"
        broken_entry.is_dir.side_effect = OSError("unreadable")
        valid_entry = MagicMock()
        valid_entry.name = "valid"
        valid_entry.path = str(tmp_path / "valid")
        valid_entry.is_dir.return_value = True
        scandir_context = MagicMock()
        scandir_context.__enter__.return_value = [broken_entry, valid_entry]

        with patch("os.scandir", return_value=scandir_context):
            result = list(_make_service()._iter_shallow_dirs(tmp_path, 1))

        assert result == [tmp_path / "valid"]


class TestNonSteamMacGameSearch:
    """Tests for the GOG-style .app search on macOS."""

    @staticmethod
    def _make_gog_bundle(apps_root: Path, name: str = "RimWorld.app") -> Path:
        """Create a Ludeon-layout RimWorld .app bundle inside apps_root."""
        bundle = apps_root / name
        (bundle / "Contents" / "Resources").mkdir(parents=True)
        (bundle / "Data").mkdir()
        (bundle / "Mods").mkdir()
        (bundle / "Version.txt").write_text("1.6.4871 rev573\n")
        return bundle

    def test_finds_gog_bundle_in_applications(self, tmp_path: Path) -> None:
        apps_root = tmp_path / "Applications"
        apps_root.mkdir()
        bundle = self._make_gog_bundle(apps_root)
        service = _make_service()

        with patch.object(
            service,
            "_macos_game_app_roots",
            return_value=(tmp_path / "missing", apps_root),
        ):
            result = service._find_non_steam_game_folder_macos()

        assert result == bundle

    def test_prefers_canonical_bundle_name(self, tmp_path: Path) -> None:
        apps_root = tmp_path / "Applications"
        apps_root.mkdir()
        self._make_gog_bundle(apps_root, name="RimWorldMac.app")
        canonical = self._make_gog_bundle(apps_root, name="RimWorld.app")
        service = _make_service()

        with patch.object(service, "_macos_game_app_roots", return_value=(apps_root,)):
            result = service._find_non_steam_game_folder_macos()

        assert result == canonical

    def test_rejects_lookalike_bundle_without_markers(self, tmp_path: Path) -> None:
        apps_root = tmp_path / "Applications"
        (apps_root / "RimWorld.app" / "Contents").mkdir(parents=True)
        service = _make_service()

        with patch.object(service, "_macos_game_app_roots", return_value=(apps_root,)):
            result = service._find_non_steam_game_folder_macos()

        assert result is None

    @pytest.mark.parametrize(
        "candidate_name", ["RimWorld", "RimWorld.app"], ids=["not_app", "no_contents"]
    )
    def test_mac_validator_rejects_invalid_bundle_structure(
        self, tmp_path: Path, candidate_name: str
    ) -> None:
        candidate = tmp_path / candidate_name
        candidate.mkdir()

        assert not _make_service()._looks_like_rimworld_mac_app(candidate)

    def test_gog_provenance_read_error_is_not_fatal(self) -> None:
        with (
            patch.object(Path, "is_dir", side_effect=OSError("unreadable")),
            patch("app.services.path_autodetect_service.logger.debug") as debug_mock,
        ):
            _make_service()._log_non_steam_provenance(Path("RimWorld.app"))

        debug_mock.assert_called_once_with(
            "Could not inspect non-Steam installation provenance"
        )

    def test_logs_gog_provenance_from_bundle_metadata(self, tmp_path: Path) -> None:
        bundle = self._make_gog_bundle(tmp_path)
        metadata_file = bundle / "Contents" / "Resources" / "goggame-294100.info"
        metadata_file.write_text("{}")

        with patch("app.services.path_autodetect_service.logger.info") as info_mock:
            _make_service()._log_non_steam_provenance(bundle)

        info_mock.assert_called_once_with(
            "Installation appears to be GOG-distributed (goggame metadata present)"
        )

    @pytest.mark.parametrize(
        "with_steam", [False, True], ids=["gog_only", "steam_wins"]
    )
    def test_get_darwin_paths_gog_vs_steam_priority(
        self, tmp_path: Path, with_steam: bool
    ) -> None:
        apps_root = tmp_path / "Applications"
        gog_bundle = self._make_gog_bundle(apps_root)
        steam_game: Path | None = None
        if with_steam:
            steam_root = tmp_path / "Library" / "Application Support" / "Steam"
            steam_root.mkdir(parents=True)
            (steam_root / "steamapps").mkdir()
            steam_game = (
                steam_root / "steamapps" / "common" / "RimWorld" / "RimWorldMac.app"
            )
            steam_game.mkdir(parents=True)
        service = _make_service()

        with (
            patch("pathlib.Path.home", return_value=tmp_path),
            patch.object(service, "_macos_game_app_roots", return_value=(apps_root,)),
        ):
            result = service.get_darwin_paths()

        assert result[0] == (steam_game if with_steam else gog_bundle)


class TestNonSteamLinuxGameSearch:
    """Tests for the GOG-style game search on Linux."""

    @staticmethod
    def _make_game_dir(path: Path) -> Path:
        """Create a directory carrying RimWorld content markers."""
        path.mkdir(parents=True)
        (path / "Version.txt").write_text("1.6.4871 rev573\n")
        (path / "Data").mkdir()
        (path / "Mods").mkdir()
        return path

    @staticmethod
    def _write_heroic_metadata(tmp_path: Path, payload: str) -> None:
        heroic_config = tmp_path / ".config" / "heroic" / "gog_store"
        heroic_config.mkdir(parents=True)
        (heroic_config / "installed.json").write_text(payload)

    def test_finds_gog_games_layout(self, tmp_path: Path) -> None:
        game_dir = self._make_game_dir(tmp_path / "GOG Games" / "RimWorld" / "game")

        with (
            patch("pathlib.Path.home", return_value=tmp_path),
            patch("sys.platform", "linux"),
        ):
            result = _make_service().get_linux_paths()

        assert result[0] == game_dir

    def test_finds_games_root_layout(self, tmp_path: Path) -> None:
        game_dir = self._make_game_dir(tmp_path / "Games" / "Heroic" / "RimWorld")

        with (
            patch("pathlib.Path.home", return_value=tmp_path),
            patch("sys.platform", "linux"),
        ):
            result = _make_service().get_linux_paths()

        assert result[0] == game_dir

    @pytest.mark.parametrize(
        "electron_store_shape",
        [True, False],
        ids=["electron_store_object", "legacy_top_level_list"],
    )
    def test_finds_heroic_metadata_custom_location(
        self, tmp_path: Path, electron_store_shape: bool
    ) -> None:
        custom_dir = self._make_game_dir(tmp_path / "custom" / "install")
        entries = [
            {
                "appName": "1207658924",
                "install_path": str(custom_dir),
                "executable": str(custom_dir / "RimWorldLinux64"),
            }
        ]
        payload = {"installed": entries} if electron_store_shape else entries
        self._write_heroic_metadata(
            tmp_path,
            json.dumps(payload),
        )

        with (
            patch("pathlib.Path.home", return_value=tmp_path),
            patch("sys.platform", "linux"),
        ):
            result = _make_service().get_linux_paths()

        assert result[0] == custom_dir

    def test_ignores_malformed_heroic_metadata(self, tmp_path: Path) -> None:
        self._write_heroic_metadata(tmp_path, "this is not json")
        game_dir = self._make_game_dir(tmp_path / "GOG Games" / "RimWorld" / "game")

        with (
            patch("pathlib.Path.home", return_value=tmp_path),
            patch("sys.platform", "linux"),
        ):
            result = _make_service().get_linux_paths()

        # Malformed metadata is skipped and the roots search still runs
        assert result[0] == game_dir

    @pytest.mark.parametrize(
        "payload",
        [
            {"installed": {}},
            {
                "installed": [
                    None,
                    {"install_path": None},
                    {"install_path": "relative/path"},
                ]
            },
        ],
        ids=["installed_not_list", "invalid_entries"],
    )
    def test_ignores_invalid_heroic_electron_store_data(
        self, tmp_path: Path, payload: object
    ) -> None:
        self._write_heroic_metadata(tmp_path, json.dumps(payload))

        with (
            patch("pathlib.Path.home", return_value=tmp_path),
            patch("sys.platform", "linux"),
        ):
            result = _make_service()._find_heroic_game_folder()

        assert result is None

    def test_ignores_oversized_heroic_metadata(self, tmp_path: Path) -> None:
        metadata_file = tmp_path / ".config" / "heroic" / "gog_store" / "installed.json"
        metadata_file.parent.mkdir(parents=True)
        metadata_file.write_bytes(
            b"x" * (PathAutodetectService._MAX_METADATA_FILE_BYTES + 1)
        )

        with (
            patch("pathlib.Path.home", return_value=tmp_path),
            patch("sys.platform", "linux"),
        ):
            result = _make_service()._find_heroic_game_folder()

        assert result is None

    def test_steam_installation_wins_over_non_steam(self, tmp_path: Path) -> None:
        steam_root = _setup_steam_root(tmp_path, ".steam/steam")
        self._make_game_dir(tmp_path / "GOG Games" / "RimWorld" / "game")

        with (
            patch("pathlib.Path.home", return_value=tmp_path),
            patch("sys.platform", "linux"),
        ):
            result = _make_service().get_linux_paths()

        assert result[0] == steam_root / "steamapps" / "common" / "RimWorld"

    @require_symlinks()
    def test_symlinked_game_dir_not_detected(self, tmp_path: Path) -> None:
        real_game = self._make_game_dir(tmp_path / "elsewhere" / "game")
        (tmp_path / "GOG Games").mkdir(parents=True)
        (tmp_path / "GOG Games" / "RimWorld").symlink_to(real_game)

        with (
            patch("pathlib.Path.home", return_value=tmp_path),
            patch("sys.platform", "linux"),
        ):
            result = _make_service().get_linux_paths()

        assert "steamapps" in str(result[0])


class TestGetExecutablePathLinux:
    """Tests for the Linux executable lookup in app.utils.generic.get_executable_path."""

    @staticmethod
    def _call(game_dir: Path) -> str | None:
        with patch("platform.system", return_value="Linux"):
            return get_executable_path(game_dir)

    @staticmethod
    def _make_executable(path: Path) -> None:
        """Create a fake game binary with the executable bit set."""
        path.write_bytes(b"placeholder")
        path.chmod(0o755)

    @pytest.mark.parametrize("binary_name", ["RimWorldLinux64", "RimWorldLinux"])
    def test_accepts_linux_native_binary(
        self, tmp_path: Path, binary_name: str
    ) -> None:
        game_dir = tmp_path / "game"
        game_dir.mkdir()
        self._make_executable(game_dir / binary_name)

        assert self._call(game_dir) == str(game_dir / binary_name)

    def test_accepts_non_executable_windows_binary_on_linux(
        self, tmp_path: Path
    ) -> None:
        """Windows .exe files are accepted without the executable bit (Wine/Proton)."""
        game_dir = tmp_path / "game"
        game_dir.mkdir()
        (game_dir / "RimWorldWin64.exe").write_bytes(b"MZ")

        assert self._call(game_dir) == str(game_dir / "RimWorldWin64.exe")

    @pytest.mark.skipif(
        platform.system() == "Windows",
        reason="os.access(X_OK) does not reflect the executable bit on Windows",
    )
    def test_rejects_non_executable_linux_binary(self, tmp_path: Path) -> None:
        """A Linux binary without the executable bit is not launchable."""
        game_dir = tmp_path / "game"
        game_dir.mkdir()
        (game_dir / "RimWorldLinux64").write_bytes(b"placeholder")

        assert self._call(game_dir) is None


class TestNonSteamWindowsGameSearch:
    """Tests for the GOG-style game search on Windows (runs on any platform)."""

    @staticmethod
    def _make_windows_game_dir(path: Path) -> Path:
        """Create a directory carrying Windows RimWorld content markers."""
        path.mkdir(parents=True)
        (path / "Version.txt").write_text("1.6.4871 rev573\n")
        (path / "RimWorldWin64.exe").write_bytes(b"MZ")
        return path

    def test_finds_gog_games_root(self, tmp_path: Path) -> None:
        game_dir = self._make_windows_game_dir(tmp_path / "GOG Games" / "RimWorld")

        with (
            patch("pathlib.Path.home", return_value=tmp_path),
            patch.object(
                PathAutodetectService,
                "_windows_game_search_roots",
                return_value=(tmp_path / "GOG Games", tmp_path / "Games"),
            ),
            patch("sys.platform", "win32"),
        ):
            result = _make_service()._find_non_steam_game_folder_windows()

        assert result == game_dir

    def test_get_windows_paths_falls_back_to_non_steam_install(
        self, tmp_path: Path
    ) -> None:
        game_dir = self._make_windows_game_dir(tmp_path / "GOG Games" / "RimWorld")
        service = _make_service()

        with (
            patch("pathlib.Path.home", return_value=tmp_path),
            patch(
                "app.services.path_autodetect_service.find_steam_folder",
                return_value=("C:/MissingSteam", False),
            ),
            patch(
                "app.services.path_autodetect_service.find_steam_rimworld",
                return_value="",
            ),
            patch.object(
                service,
                "_find_non_steam_game_folder_windows",
                return_value=game_dir,
            ),
        ):
            result = service.get_windows_paths()

        assert result[0] == game_dir

    @pytest.mark.parametrize("source", ["registry", "heroic"])
    def test_windows_launcher_metadata_precedes_root_scan(
        self, tmp_path: Path, source: str
    ) -> None:
        game_dir = self._make_windows_game_dir(tmp_path / source / "RimWorld")
        service = _make_service()
        registry_result = game_dir if source == "registry" else None
        heroic_result = game_dir if source == "heroic" else None

        with (
            patch.object(
                service,
                "_find_gog_registry_game_folder",
                return_value=registry_result,
            ),
            patch.object(
                service, "_find_heroic_game_folder", return_value=heroic_result
            ) as heroic_mock,
            patch.object(service, "_windows_game_search_roots") as roots_mock,
        ):
            result = service._find_non_steam_game_folder_windows()

        assert result == game_dir
        roots_mock.assert_not_called()
        if source == "registry":
            heroic_mock.assert_not_called()

    def test_windows_search_returns_none_when_roots_are_absent(
        self, tmp_path: Path
    ) -> None:
        service = _make_service()

        with (
            patch.object(service, "_find_gog_registry_game_folder", return_value=None),
            patch.object(service, "_find_heroic_game_folder", return_value=None),
            patch.object(
                service,
                "_windows_game_search_roots",
                return_value=(tmp_path / "missing",),
            ),
        ):
            result = service._find_non_steam_game_folder_windows()

        assert result is None

    def test_windows_search_roots_include_standard_locations(
        self, tmp_path: Path
    ) -> None:
        with patch("pathlib.Path.home", return_value=tmp_path):
            roots = _make_service()._windows_game_search_roots()

        assert roots == (
            Path("C:/GOG Games"),
            tmp_path / "GOG Games",
            tmp_path / "Games",
        )

    def test_looks_like_rimworld_windows_dir(self, tmp_path: Path) -> None:
        game_dir = self._make_windows_game_dir(tmp_path / "game")
        assert _make_service()._looks_like_rimworld_windows_dir(game_dir)

    def test_looks_like_rimworld_windows_dir_rejects_lookalike(
        self, tmp_path: Path
    ) -> None:
        lookalike = tmp_path / "RimWorld"
        lookalike.mkdir()
        (lookalike / "readme.txt").write_text("hello")
        assert not _make_service()._looks_like_rimworld_windows_dir(lookalike)

    @pytest.mark.parametrize("value_name", ["path", "exe", "EXE"])
    def test_gog_registry_lookup_uses_supported_values(
        self, tmp_path: Path, value_name: str
    ) -> None:
        game_dir = self._make_windows_game_dir(tmp_path / "CustomDrive" / "RimWorld")
        registry_value = (
            str(game_dir)
            if value_name == "path"
            else str(game_dir / "RimWorldWin64.exe")
        )
        fake_winreg = _FakeWinreg(
            {
                "SOFTWARE": {
                    "WOW6432Node": {
                        "GOG.com": {
                            "Games": {
                                "1207658903": {
                                    "__values__": {value_name: registry_value}
                                }
                            }
                        }
                    }
                }
            }
        )

        with (
            patch.dict("sys.modules", {"winreg": fake_winreg}),
            patch("sys.platform", "win32"),
        ):
            result = _make_service()._find_gog_registry_game_folder()

        assert result == game_dir

    def test_gog_registry_falls_back_to_exe_when_path_is_invalid(
        self, tmp_path: Path
    ) -> None:
        game_dir = self._make_windows_game_dir(tmp_path / "CustomDrive" / "RimWorld")
        fake_winreg = _FakeWinreg(
            {
                "SOFTWARE": {
                    "WOW6432Node": {
                        "GOG.com": {
                            "Games": {
                                "1207658903": {
                                    "__values__": {
                                        "path": str(tmp_path / "stale-install-path"),
                                        "exe": str(game_dir / "RimWorldWin64.exe"),
                                    }
                                }
                            }
                        }
                    }
                }
            }
        )

        with (
            patch.dict("sys.modules", {"winreg": fake_winreg}),
            patch("sys.platform", "win32"),
        ):
            result = _make_service()._find_gog_registry_game_folder()

        assert result == game_dir

    def test_gog_registry_lookup_ignores_non_rimworld_games(
        self, tmp_path: Path
    ) -> None:
        other_game = tmp_path / "OtherGame"
        other_game.mkdir(parents=True)
        (other_game / "Game.exe").write_bytes(b"MZ")
        fake_winreg = _FakeWinreg(
            {
                "SOFTWARE": {
                    "WOW6432Node": {
                        "GOG.com": {
                            "Games": {
                                "1421409411": {"__values__": {"path": str(other_game)}}
                            }
                        }
                    }
                }
            }
        )

        with (
            patch.dict("sys.modules", {"winreg": fake_winreg}),
            patch("sys.platform", "win32"),
        ):
            result = _make_service()._find_gog_registry_game_folder()

        assert result is None

    def test_gog_registry_lookup_ignores_invalid_values(self) -> None:
        fake_winreg = _FakeWinreg(
            {
                "SOFTWARE": {
                    "WOW6432Node": {
                        "GOG.com": {
                            "Games": {
                                "1207658903": {
                                    "__values__": {
                                        "path": "",
                                        "exe": 123,
                                        "EXE": None,
                                    }
                                }
                            }
                        }
                    }
                }
            }
        )

        with (
            patch.dict("sys.modules", {"winreg": fake_winreg}),
            patch("sys.platform", "win32"),
        ):
            result = _make_service()._find_gog_registry_game_folder()

        assert result is None

    def test_gog_registry_lookup_handles_missing_root_key(self) -> None:
        fake_winreg = _FakeWinreg({})

        with (
            patch.dict("sys.modules", {"winreg": fake_winreg}),
            patch("sys.platform", "win32"),
        ):
            result = _make_service()._find_gog_registry_game_folder()

        assert result is None

    def test_gog_registry_lookup_skips_unreadable_game_subkey(
        self, tmp_path: Path
    ) -> None:
        game_dir = self._make_windows_game_dir(tmp_path / "RimWorld")
        fake_winreg = _FakeWinreg(
            {
                "SOFTWARE": {
                    "WOW6432Node": {
                        "GOG.com": {
                            "Games": {
                                "broken": "unreadable",
                                "1207658903": {"__values__": {"path": str(game_dir)}},
                            }
                        }
                    }
                }
            }
        )

        with (
            patch.dict("sys.modules", {"winreg": fake_winreg}),
            patch("sys.platform", "win32"),
        ):
            result = _make_service()._find_gog_registry_game_folder()

        assert result == game_dir

    def test_gog_registry_lookup_returns_none_off_windows(self) -> None:
        with patch("sys.platform", "darwin"):
            result = _make_service()._find_gog_registry_game_folder()

        assert result is None

    def test_heroic_metadata_path_per_platform(self) -> None:
        with (
            patch("sys.platform", "win32"),
            patch("pathlib.Path.home", return_value=Path("/users/tester")),
        ):
            windows_path = PathAutodetectService._heroic_gog_metadata_file()
        with (
            patch("sys.platform", "linux"),
            patch("pathlib.Path.home", return_value=Path("/home/tester")),
        ):
            linux_path = PathAutodetectService._heroic_gog_metadata_file()

        assert windows_path == Path(
            "/users/tester/AppData/Roaming/heroic/gog_store/installed.json"
        )
        assert linux_path == Path(
            "/home/tester/.config/heroic/gog_store/installed.json"
        )


class _FakeWinreg:
    """Minimal winreg stand-in serving a fixed key tree (read-only)."""

    HKEY_LOCAL_MACHINE = "HKEY_LOCAL_MACHINE"

    def __init__(self, tree: dict[str, Any]) -> None:
        self._tree: dict[str, Any] = tree

    class _Key:
        def __init__(self, subkeys: dict[str, Any], values: dict[str, object]) -> None:
            self._subkeys: dict[str, Any] = subkeys
            self._values: dict[str, object] = values

        def __enter__(self) -> _FakeWinreg._Key:
            return self

        def __exit__(self, *args: object) -> None:
            pass

    def OpenKey(self, root: str | _FakeWinreg._Key, path: str) -> _FakeWinreg._Key:
        # winreg.OpenKey accepts either a predefined root key or an already
        # opened key; relative paths resolve against the latter's subkeys.
        node: dict[str, Any] = (
            root._subkeys if isinstance(root, self._Key) else self._tree
        )
        normalized = path.replace("/", "\\")
        for part in normalized.split("\\"):
            child: Any = node.get(part)
            if not isinstance(child, dict):
                raise FileNotFoundError(path)
            node = child
        raw_values: Any = node.get("__values__", {})
        values: dict[str, object] = (
            cast("dict[str, object]", raw_values)
            if isinstance(raw_values, dict)
            else {}
        )
        return self._Key(node, values)

    def EnumKey(self, key: _FakeWinreg._Key, index: int) -> str:
        names = [n for n in key._subkeys if n != "__values__"]
        if index >= len(names):
            raise OSError("no more data")
        return names[index]

    def QueryValueEx(
        self, key: _FakeWinreg._Key, value_name: str
    ) -> tuple[object, str]:
        if value_name not in key._values:
            raise FileNotFoundError(value_name)
        return (key._values[value_name], "REG_SZ")

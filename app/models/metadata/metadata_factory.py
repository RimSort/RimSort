import itertools
import os
import re
import struct
import traceback
from collections.abc import Sequence
from functools import cache
from pathlib import Path
from typing import Any
from xml.dom import Node, minidom
from xml.parsers.expat import ExpatError, ParserCreate

import msgspec
from loguru import logger

from app.models.metadata.metadata_structure import (
    AboutXmlMod,
    BaseRules,
    CaseInsensitiveSet,
    CaseInsensitiveStr,
    DependencyMod,
    ExternalRule,
    ExternalRulesSchema,
    ListedMod,
    ModsConfig,
    ModType,
    Rules,
    ScenarioMod,
    SteamDbSchema,
)
from app.services.game_layout_service import resolve_game_layout
from app.utils.constants import DEFAULT_MISSING_PACKAGEID, RIMWORLD_DLC_METADATA

# Import pygit2 through the SSL-safe loader so libgit2's TLS certificate
# locations are initialized correctly in bundled builds. See
# app/utils/pygit2_loader.py and https://github.com/RimSort/RimSort/issues/2234.
from app.utils.pygit2_loader import pygit2
from app.utils.xml import json_to_xml_write, xml_path_to_json


class MalformedDataException(Exception):
    """
    Exception raised when the data given is detected to be malformed.
    """

    def __init__(self, message: str):
        super().__init__(message)
        self.message = f"Malformed data: {message}"


def value_extractor(
    input: dict[str, str] | dict[str, list[str]] | Sequence[str] | str,
    strip_str: bool = True,
) -> str | list[Any] | dict[str, str] | dict[str, list[str]]:
    """
    Extract the value from a mod_data entry.
    Stops at the outermost string.
    Stops if more than one key other than #text and @IgnoreIfNoMatchingField is found.

    :param input: The dictionary or string or list of strings to extract the value from.
    :param strip_str: If True, strip the string of leading and trailing whitespace.
    :return: The extracted value or the input string.
    :raises:

    """
    if isinstance(input, str):
        return input.strip() if strip_str else input
    elif isinstance(input, Sequence):
        # Convert sequence to list
        return [value_extractor(item) for item in input]
    elif isinstance(input, dict):
        # If only one key, recurse into the value
        if len(input) == 1:
            return value_extractor(next(iter(input.values())))
        elif input.keys() == {"@IgnoreIfNoMatchingField", "#text"}:
            return input["#text"]
        else:
            return input


def read_mods_config(path: Path) -> ModsConfig | None:
    """
    Read the mods config from the given path.

    :param path: The path to the mods config.
    :return: The ModsConfig object.
    """
    if not path.exists() or not path.is_file():
        logger.warning(f"Mods config not found at path: {path}")
        return None

    try:
        json_string = xml_path_to_json(str(path))

        mods_config = json_string.get("ModsConfigData", None)
        if mods_config is None:
            logger.error("Error reading mods config: ModsConfigData not found.")
            return None

        version = mods_config.get("version", None)
        activeMods = value_extractor(mods_config.get("activeMods", None))
        knownExpansions = value_extractor(mods_config.get("knownExpansions", None))

        if version is None or activeMods is None or knownExpansions is None:
            logger.error("Error reading mods config: Required fields not found.")
            return None

        if (
            not isinstance(version, str)
            or not isinstance(activeMods, list)
            or not isinstance(knownExpansions, list)
        ):
            logger.error(
                "Error reading mods config: Required fields have invalid types."
            )
            return None

        return ModsConfig(
            version=version, activeMods=activeMods, knownExpansions=knownExpansions
        )
    except Exception as e:
        logger.error(f"Failed to read mods config: {e}")
        return None


def write_mods_config(path: Path, mods_config: ModsConfig) -> bool:
    """
    Write the mods config to the given path.

    :param path: The path to write the mods config to.
    :param mods_config: The ModsConfig object.
    """
    try:
        json_to_xml_write(
            {"ModsConfigData": mods_config.to_dict()}, str(path), raise_errs=True
        )
        return True
    except Exception as e:
        logger.error(f"Failed to write mods config: {e}")
        return False


def match_version(
    input: dict[str, str] | dict[str, list[str]],
    target_version: str,
    stop_at_first: bool = True,
) -> tuple[bool, None | list[str] | str]:
    """Attempts to match an input key with the target version using regex.

    If the key is not found, the function returns None.
    If the matching key(s) is found, the function returns the value of the key(s) in a list.

    If the input target_version cannot be parsed, the function returns None.

    :param input: The dictionary to search for the key.
    :param target_version: The version to match. Should be of the format 'major.minor'.
    :param stop_at_first: If True, the function will return the first match found only."""
    try:
        major, minor = target_version.split(".")[:2]
        version_regex = f"v{major}.{minor}"
    except ValueError:
        return False, None

    if stop_at_first:  # noqa: SIM102
        if (
            (result := input.get(version_regex, None))
            and result is not None
            or (result := input.get(f"{major}.{minor}", None))
            and result is not None
        ):
            return True, result

    results = []
    for key, value in input.items():
        if re.match(version_regex, key):
            if stop_at_first:
                return True, value
            if isinstance(value, list):
                results.extend(value)
            else:
                results.append(value)

    if not results:
        return False, None

    return True, results


def create_scenario_mod(scenario_data: dict[str, Any]) -> tuple[bool, ScenarioMod]:
    mod = ScenarioMod()
    if "meta" in scenario_data:
        game_version = value_extractor(scenario_data["meta"].get("gameVersion", False))
        if isinstance(game_version, str):
            mod.supported_versions = {game_version}
        elif isinstance(game_version, list):
            mod.supported_versions = set(game_version)
    else:
        _set_mod_invalid(
            mod, "No metadata found for scenario. This scenario may be invalid."
        )
        return False, mod

    if "scenario" in scenario_data:
        scenario_data = scenario_data["scenario"]

        name = value_extractor(scenario_data.get("name", False))
        summary = value_extractor(scenario_data.get("summary", ""))
        description = value_extractor(scenario_data.get("description", ""))

        if isinstance(name, str):
            mod.name = name
        else:
            _set_mod_invalid(
                mod, "Couldn't parse a valid name. This scenario may be invalid."
            )

        if isinstance(summary, str):
            mod.summary = summary
        else:
            _set_mod_invalid(
                mod, "Summary parsed seems invalid. This scenario may be invalid."
            )

        if isinstance(description, str):
            mod.description = description
        else:
            _set_mod_invalid(
                mod, "Description parsed seems invalid. This scenario may be invalid."
            )
    else:
        _set_mod_invalid(mod, "No scenario data found. This scenario may be invalid.")
        return False, mod

    return mod.valid, mod


def create_about_mod(
    mod_data: dict[str, Any],
    target_version: str,
    prefer_versioned: bool = True,
) -> tuple[bool, AboutXmlMod]:
    """Factory method for creating a ListedMod object.

    :param mod_data: The dictionary containing the mod data.
    :param target_version: The version of RimWorld to target.
    :param prefer_versioned: When True, ByVersion keys override base values
        (non-additive). When False, ByVersion keys are ignored.
    :return: A tuple containing a boolean indicating if the mod is valid and the mod object."""
    mod = _parse_basic(mod_data, AboutXmlMod())

    if not isinstance(mod, AboutXmlMod):
        ruled_mod = AboutXmlMod()
        ruled_mod.__dict__ = mod.__dict__
        mod = ruled_mod

    mod = _parse_optional(mod_data, mod, target_version, prefer_versioned)

    return mod.valid, mod


def _set_mod_invalid(mod: ListedMod, message: str) -> ListedMod:
    """
    Set the mod to be invalid and log a warning message.

    :param mod: ListedMod to be set as valid False.
    :param message: The message to be logged as a warning
    :return: The ListedMod now set as invalid.
    """
    mod.valid = False
    logger.warning(message)
    return mod


def _generate_legacy_package_id(mod_data: dict[str, Any]) -> str | None:
    """Match RimWorld's legacy ID using untrimmed metadata and UTF-16 characters."""
    if "packageId" in mod_data:
        package_id = value_extractor(mod_data["packageId"], strip_str=False)
        if package_id != "":
            return None

    author = value_extractor(mod_data.get("author", False), strip_str=False)
    name = value_extractor(mod_data.get("name", False), strip_str=False)
    description = value_extractor(
        mod_data.get("description", "No description provided."), strip_str=False
    )
    if (
        not isinstance(author, str)
        or not author.strip()
        or not isinstance(name, str)
        or not name.strip()
        or not isinstance(description, str)
    ):
        return None

    suffix = "none"
    if description:
        stable_hash = 23
        for (code,) in struct.iter_unpack(
            "<H", description.encode("utf-16-le", errors="surrogatepass")
        ):
            stable_hash = (stable_hash * 31 + code) & 0xFFFFFFFF
        if stable_hash >= 0x80000000:
            stable_hash -= 0x100000000
        suffix = str(abs(stable_hash))[:3]

    parts = []
    for part in (author + suffix, name):
        converted = []
        for (code,) in struct.iter_unpack(
            "<H", part.encode("utf-16-le", errors="surrogatepass")
        ):
            if code >= 128 or not chr(code).isalnum():
                code = code % 25 + 65
            converted.append(chr(code))
        parts.append("".join(converted))
    return ".".join(parts)


def _raw_legacy_xml_text(xml_data: bytes) -> dict[str, list[tuple[int, str]]]:
    """Retain literal line endings, which Expat's character handler normalizes."""
    tags: list[str] = []
    chunks: dict[str, list[tuple[int, list[str]]]] = {}
    in_cdata = False

    def collect(text: str) -> None:
        if len(tags) == 2:
            nodes = chunks.setdefault(tags[-1], [])
            if not in_cdata and (not nodes or nodes[-1][0] != Node.TEXT_NODE):
                nodes.append((Node.TEXT_NODE, []))
            nodes[-1][1].append(text)

    def start_cdata() -> None:
        nonlocal in_cdata
        in_cdata = True
        if len(tags) == 2:
            chunks.setdefault(tags[-1], []).append((Node.CDATA_SECTION_NODE, []))

    def end_cdata() -> None:
        nonlocal in_cdata
        in_cdata = False

    parser = ParserCreate()
    parser.StartElementHandler = lambda name, _attrs: tags.append(name)
    parser.EndElementHandler = lambda _name: tags.pop()
    parser.StartCdataSectionHandler = start_cdata
    parser.EndCdataSectionHandler = end_cdata
    parser.DefaultHandlerExpand = collect
    parser.Parse(xml_data, True)
    return {
        tag: [(kind, "".join(parts)) for kind, parts in nodes]
        for tag, nodes in chunks.items()
    }


def _decode_xml_reference(match: re.Match[str]) -> str:
    reference = match.group(1)
    if reference.startswith("#"):
        digits = reference[1:]
        base = 10
        if digits.startswith("x"):
            digits = digits[1:]
            base = 16
        return chr(int(digits, base))
    return {"amp": "&", "lt": "<", "gt": ">", "quot": '"', "apos": "'"}[reference]


def _legacy_package_id_from_xml(path: Path) -> str | None:
    """Read original text before the general XML reader strips display values."""
    try:
        xml_data = path.read_bytes()
        document = minidom.parseString(xml_data)
        if document.doctype is not None:
            document.unlink()
            return None
        raw_text = _raw_legacy_xml_text(xml_data)
    except ExpatError, OSError, LookupError, ValueError:
        return None
    with document:
        root = document.documentElement
        if root is None:
            return None
        raw_data = {}
        seen: set[str] = set()
        for element in root.childNodes:
            if not isinstance(element, minidom.Element):
                continue
            tag = element.tagName
            if tag not in ("packageId", "author", "name", "description"):
                continue
            if tag in seen:
                return None
            seen.add(tag)
            if element.getAttribute("IsNull").lower() == "true":
                if tag in ("author", "name"):
                    return None
                raw_data[tag] = ""
                continue
            preserve_space = (
                element.getAttribute("xml:space") or root.getAttribute("xml:space")
            ) == "preserve"
            if any(not isinstance(child, minidom.Text) for child in element.childNodes):
                return None
            content = []
            for kind, value in raw_text.get(tag, []):
                is_whitespace = False
                if kind == Node.TEXT_NODE:
                    decimal_reference = re.search(r"&#[0-9]+;", value) is not None
                    value = re.sub(
                        r"&(#x[0-9a-fA-F]+|#[0-9]+|amp|lt|gt|quot|apos);",
                        _decode_xml_reference,
                        value,
                    )
                    is_whitespace = not value.strip(" \t\r\n") and not decimal_reference
                    if is_whitespace and not preserve_space:
                        continue
                content.append((value, is_whitespace))
            if not content:
                raw_data[tag] = ""
            elif len(content) == 1:
                value, is_whitespace = content[0]
                if is_whitespace:
                    continue
                raw_data[tag] = value
            elif tag != "description":
                return None
    return _generate_legacy_package_id(raw_data)


def _parse_basic(mod_data: dict[str, Any], mod: AboutXmlMod) -> AboutXmlMod:
    """
    Parse the basic fields from the mod_data and set them on the mod object.
    Missing legacy IDs are generated when possible; unresolved IDs get a sentinel.

    :param mod_data: Dictionary with string keys to be used as the data source.
    :param mod: ListedMod the Listed mod that is the target of data being filled.
    :return: The filled out ListedMod
    """
    package_id = value_extractor(mod_data.get("packageId", False))
    if isinstance(package_id, str) and package_id.strip():
        mod.package_id = CaseInsensitiveStr(package_id)
    elif legacy_id := _generate_legacy_package_id(mod_data):
        mod.package_id = CaseInsensitiveStr(legacy_id)
    else:
        mod.package_id = CaseInsensitiveStr(DEFAULT_MISSING_PACKAGEID)
    if mod.package_id == DEFAULT_MISSING_PACKAGEID:
        logger.warning(
            f"packageId missing or invalid: {package_id}. Assigned sentinel '{DEFAULT_MISSING_PACKAGEID}'."
        )

    # Prioritize app id from about.xml over hardcoded DLC app id
    steam_app_id = value_extractor(mod_data.get("steamAppId", False))
    if isinstance(steam_app_id, str) and steam_app_id.isdigit():
        mod.steam_app_id = int(steam_app_id)
    elif mod.package_id in get_dlc_packageid_appid_map():
        mod.steam_app_id = int(get_dlc_packageid_appid_map()[mod.package_id])

    # Official DLC About.xml files omit <name> and <description>
    dlc_appid = get_dlc_packageid_appid_map().get(mod.package_id)
    dlc_meta = RIMWORLD_DLC_METADATA.get(dlc_appid, {}) if dlc_appid else {}

    name = value_extractor(mod_data.get("name", False))
    if isinstance(name, str):
        mod.name = name
    elif dlc_meta:
        mod.name = dlc_meta["name"]
    else:
        mod.name = mod.package_id

    description = value_extractor(mod_data.get("description", False))
    if isinstance(description, str):
        mod.description = description
    elif dlc_meta:
        mod.description = dlc_meta["description"]

    author = value_extractor(mod_data.get("author", False))
    authors = value_extractor(mod_data.get("authors", False))

    if isinstance(author, str):
        mod.authors.append(author)

    # Normalize authors to list[str]
    normalized_authors: list[str] = []
    if isinstance(authors, dict) and authors.get("li"):
        li = authors.get("li")
        if isinstance(li, list):
            normalized_authors = [str(a) for a in li if a]
        elif isinstance(li, str):
            normalized_authors = [li]
    elif isinstance(authors, list):
        normalized_authors = [str(a) for a in authors if a]
    elif isinstance(authors, str):
        normalized_authors = [authors]
    else:
        normalized_authors = []

    mod.authors.extend(normalized_authors)

    supported_versions = value_extractor(mod_data.get("supportedVersions", False))
    if isinstance(supported_versions, list):
        mod.supported_versions = set(supported_versions)
    elif isinstance(supported_versions, str):
        mod.supported_versions = {supported_versions}

    return mod


def _parse_optional(
    mod_data: dict[str, Any],
    mod: AboutXmlMod,
    target_version: str,
    prefer_versioned: bool = True,
) -> AboutXmlMod:
    """
    Parse the optional fields from the mod_data and set them on the mod object.
    """

    mod_version = value_extractor(mod_data.get("modVersion", False))
    if mod_version and isinstance(mod_version, str):
        mod.mod_version = mod_version

    mod_icon_path = value_extractor(mod_data.get("modIconPath", False))
    if mod_icon_path and isinstance(mod_icon_path, str):
        mod.mod_icon_path = Path(mod_icon_path)

    url = value_extractor(mod_data.get("url", False))
    if url and isinstance(url, str):
        mod.url = url

    mod.about_rules = create_base_rules(mod_data, target_version, prefer_versioned)

    descriptions_by_version: bool | dict[str, str] = mod_data.get(
        "descriptionsByVersion", False
    )
    if isinstance(descriptions_by_version, dict):
        _, description = match_version(descriptions_by_version, target_version)
        if description and isinstance(description, str):
            mod.description = description

    return mod


def _set_mod_type(
    mod: ListedMod, local_path: Path, rimworld_path: Path, workshop_path: Path | None
) -> ListedMod:
    """
    Set the mod type based on the paths given.

    :param mod: The mod to set the type on.
    :param local_path: The path to the local mod.
    :param rimworld_path: The path to the RimWorld mods folder.
    :param workshop_path: The path to the workshop folder.
    :return: The mod with the type set.
    """
    if mod.mod_path is None:
        mod.mod_type = ModType.UNKNOWN
        return mod

    parent_path = mod.mod_path.parent
    layout = (
        resolve_game_layout(rimworld_path)
        if parent_path.name.casefold() == "data"
        else None
    )
    if layout is not None and parent_path == layout.data_path:
        mod.mod_type = ModType.LUDEON
    elif parent_path == workshop_path:
        mod.mod_type = ModType.STEAM_WORKSHOP
    elif parent_path == local_path:
        published_file_id_path = mod.mod_path / Path("About/PublishedFileId.txt")
        if (
            published_file_id_path.exists()
            and mod.published_file_id == mod.mod_path.name
        ):
            # SteamCMD installs Workshop items into directories named after their
            # PublishedFileId. Some Workshop items also ship a .git directory,
            # which must not take precedence over that SteamCMD layout.
            mod.mod_type = ModType.STEAM_CMD
            return mod

        try:
            repo = pygit2.discover_repository(str(mod.mod_path))

            if (
                repo is not None
                and Path(repo).exists()
                and Path(repo).parent == mod.mod_path
            ):
                mod.mod_type = ModType.GIT
                return mod
        except pygit2.GitError as e:
            logger.error(
                f"Encountered git error while trying to discover git repository at: {mod.mod_path}"
            )
            logger.error(e)

        if published_file_id_path.exists():
            mod.mod_type = ModType.STEAM_CMD
        else:
            mod.mod_type = ModType.LOCAL

    return mod


def _match_byversion_raw(
    byversion_data: dict[str, Any],
    target_version: str,
) -> tuple[bool, Any]:
    """Match a ByVersion dict against a target version, returning the raw value.

    Unlike ``match_version``, this does **not** apply truthiness filtering on
    the matched value.  An empty dict/list value is a valid match (meaning
    "no entries for this version"), so we distinguish "key found" from
    "key not found" via the boolean.

    :param byversion_data: The raw ByVersion dict straight from mod_data
        (e.g. ``{"v1.5": {"li": ["mod.a"]}}``)
    :param target_version: RimWorld version string like ``"1.5.1234"``.
    :return: ``(True, raw_value)`` when a version key matches, ``(False, None)``
        otherwise.
    """
    try:
        major, minor = target_version.split(".")[:2]
    except ValueError:
        return False, None

    version_regex = f"v{major}.{minor}"

    # Direct key lookup first (most common case)
    if version_regex in byversion_data:
        return True, byversion_data[version_regex]
    if f"{major}.{minor}" in byversion_data:
        return True, byversion_data[f"{major}.{minor}"]

    # Regex fallback for keys like "v1.5.1234"
    for key, value in byversion_data.items():
        if re.match(version_regex, key):
            return True, value

    return False, None


def create_base_rules(
    mod_data: dict[str, Any],
    target_version: str,
    prefer_versioned: bool = True,
) -> BaseRules | Rules:
    """Create base load-order rules from mod About.xml data.

    :param mod_data: Parsed mod metadata dict.
    :param target_version: RimWorld version string (e.g. ``"1.5.1234"``).
    :param prefer_versioned: When ``True`` (default) and a ``*ByVersion`` key
        matches *target_version*, the versioned values **replace** the
        corresponding base values (non-additive override).  When ``False``,
        all ``*ByVersion`` keys are ignored and only base values are used.
    """
    rules = BaseRules()

    # ── Dependencies ──────────────────────────────────────────────────
    mod_dependencies = value_extractor(mod_data.get("modDependencies", []))
    mod_dependencies = (
        mod_dependencies if isinstance(mod_dependencies, list) else [mod_dependencies]
    )

    if prefer_versioned:
        byversion_deps = mod_data.get("modDependenciesByVersion", {})
        if isinstance(byversion_deps, dict) and byversion_deps:
            matched, versioned_deps_raw = _match_byversion_raw(
                byversion_deps, target_version
            )
            if matched:
                # Non-additive override: replace base deps entirely
                versioned_deps = (
                    value_extractor(versioned_deps_raw) if versioned_deps_raw else []
                )
                mod_dependencies = (
                    versioned_deps
                    if isinstance(versioned_deps, list)
                    else [versioned_deps]
                    if versioned_deps
                    else []
                )

    for dependency in mod_dependencies:
        if isinstance(dependency, dict):
            if not dependency or dependency.get("@isNull") == "True":
                continue
            deps: dict[str, Any] = {}
            for key, value in dependency.items():
                if isinstance(value, str):
                    deps[key] = value
                elif key == "alternativePackageIds" and isinstance(value, dict):
                    # Parse <alternativePackageIds> list
                    alt_li = value.get("li")
                    alt_list: list[str] = []
                    if isinstance(alt_li, list):
                        for v in alt_li:
                            if isinstance(v, str):
                                alt_list.append(v)
                            elif (
                                isinstance(v, dict)
                                and "#text" in v
                                and isinstance(v["#text"], str)
                            ):
                                alt_list.append(v["#text"])  # MayRequire-like form
                    elif isinstance(alt_li, str):
                        alt_list.append(alt_li)
                    # Store as a normalized list for create_mod_dependency
                    if alt_list:
                        deps["alternativePackageIds"] = alt_list
                elif isinstance(value, dict) and (
                    not value or value.get("@isNull") == "True"
                ):
                    continue
                else:
                    logger.warning(
                        f"Skipping invalid dependency value: {value}. This mod's about.xml may be invalid."
                    )

            dep = create_mod_dependency(deps)

            if dep.package_id in rules.dependencies:
                logger.warning(
                    f"Duplicate dependency found: {dep.package_id}. Skipping."
                )
            else:
                rules.dependencies[dep.package_id] = dep
        elif dependency:
            logger.warning(
                f"Skipping invalid dependency: {dependency}. This mod may be invalid."
            )

    # ── Load Before / Load After ──────────────────────────────────────
    def load_operations(
        mod_data: dict[str, Any],
        key: str,
        force_key: str,
        target_version: str,
        prefer_versioned: bool,
    ) -> CaseInsensitiveSet:
        load = value_extractor(mod_data.get(key, []))
        load = load if isinstance(load, list) else [load]

        if prefer_versioned:
            byversion = mod_data.get(f"{key}ByVersion", {})
            if isinstance(byversion, dict) and byversion:
                matched, versioned_raw = _match_byversion_raw(byversion, target_version)
                if matched:
                    # Non-additive override: replace base with versioned values
                    versioned = value_extractor(versioned_raw) if versioned_raw else []
                    load = (
                        versioned
                        if isinstance(versioned, list)
                        else [versioned]
                        if versioned
                        else []
                    )

        # forceLoad* is ALWAYS applied regardless of prefer_versioned
        forceLoad = value_extractor(mod_data.get(force_key, []))
        forceLoad = forceLoad if isinstance(forceLoad, list) else [forceLoad]
        load.extend(forceLoad)

        load = [item for item in load if isinstance(item, (str, CaseInsensitiveStr))]

        return CaseInsensitiveSet(load)

    # Load Before
    rules.load_before = load_operations(
        mod_data, "loadBefore", "forceLoadBefore", target_version, prefer_versioned
    )

    # Load After
    rules.load_after = load_operations(
        mod_data, "loadAfter", "forceLoadAfter", target_version, prefer_versioned
    )

    # ── incompatibleWith ──────────────────────────────────────────────
    incompatible_with = value_extractor(mod_data.get("incompatibleWith", []))
    incompatible_with = (
        incompatible_with
        if isinstance(incompatible_with, list)
        else [incompatible_with]
    )

    if prefer_versioned:
        byversion_incompat = mod_data.get("incompatibleWithByVersion", {})
        if isinstance(byversion_incompat, dict) and byversion_incompat:
            matched, incompat_raw = _match_byversion_raw(
                byversion_incompat, target_version
            )
            if matched:
                # Non-additive override: replace base incompatibles
                versioned_incompat = (
                    value_extractor(incompat_raw) if incompat_raw else []
                )
                incompatible_with = (
                    versioned_incompat
                    if isinstance(versioned_incompat, list)
                    else [versioned_incompat]
                    if versioned_incompat
                    else []
                )

    incompatible_with = [
        item
        for item in incompatible_with
        if isinstance(item, (str, CaseInsensitiveStr))
    ]
    rules.incompatible_with = CaseInsensitiveSet(incompatible_with)

    return rules


def create_mod_dependency(input_dict: dict[str, str]) -> DependencyMod:
    """
    Create a DependencyMod object from the input dictionary.

    :param input_dict: The dictionary containing the mod data.
    :return: The DependencyMod object.
    """
    mod = DependencyMod()
    package_id = input_dict.get("packageId", False)
    if isinstance(package_id, str):
        mod.package_id = CaseInsensitiveStr(package_id)

    name = input_dict.get("displayName", False)
    if isinstance(name, str):
        mod.name = name

    workshop_url = input_dict.get("workshopUrl", False)
    if isinstance(workshop_url, str):
        mod.workshop_url = workshop_url

    # New: alternativePackageIds support
    alts = input_dict.get("alternativePackageIds", False)
    if isinstance(alts, list):
        for a in alts:
            if isinstance(a, str) and a.strip():
                mod.alternative_package_ids.add(CaseInsensitiveStr(a))

    return mod


def _create_about_mod_from_xml(
    base_path: Path,
    mod_xml_path: Path,
    target_version: str,
    prefer_versioned: bool = True,
) -> tuple[bool, AboutXmlMod]:
    try:
        mod_data = xml_path_to_json(str(mod_xml_path))
    except Exception:
        logger.error(
            f"Unable to parse {mod_xml_path} with the exception: {traceback.format_exc()}"
        )
        return False, AboutXmlMod(valid=False)

    mod_data = {k.lower(): v for k, v in mod_data.items()}
    mod_data = mod_data.get("modmetadata", {})

    if not mod_data:
        logger.error(f"Could not parse {mod_xml_path}.")
        return False, AboutXmlMod(valid=False)

    package_id = value_extractor(mod_data.get("packageId", False))
    if not isinstance(package_id, str) or not package_id:
        legacy_id = _legacy_package_id_from_xml(mod_xml_path)
        mod_data["packageId"] = legacy_id or DEFAULT_MISSING_PACKAGEID

    valid, mod = create_about_mod(mod_data, target_version, prefer_versioned)

    mod.mod_path = base_path
    return valid, mod


def _create_scenario_mod_from_rsc(
    base_path: Path, mod_rsc_path: Path
) -> tuple[bool, ScenarioMod]:
    try:
        mod_data = xml_path_to_json(str(mod_rsc_path))
    except Exception:
        logger.error(
            f"Unable to parse {mod_rsc_path} with the exception: {traceback.format_exc()}"
        )
        return False, ScenarioMod(valid=False)

    mod_data = {k.lower(): v for k, v in mod_data.items()}
    mod_data = mod_data.get("savedscenario", {})

    if not mod_data:
        logger.error(f"Could not parse {mod_rsc_path}.")
        return False, ScenarioMod(valid=False)

    valid, mod = create_scenario_mod(mod_data)

    mod.mod_path = base_path

    return valid, mod


def create_rules_from_external_rules(external_rule: ExternalRule) -> Rules:
    rules = Rules()

    rules.load_before = CaseInsensitiveSet(external_rule.loadBefore.keys())
    rules.load_after = CaseInsensitiveSet(external_rule.loadAfter.keys())

    rules.load_first = external_rule.loadTop.value
    rules.load_last = external_rule.loadBottom.value

    return rules


def _find_about_xml(mod_path: Path) -> Path | None:
    """Case-insensitive lookup for About/About.xml inside a mod directory."""
    for entry in mod_path.iterdir():
        if entry.name.lower() == "about" and entry.is_dir():
            for child in entry.iterdir():
                if child.name.lower() == "about.xml" and child.is_file():
                    if entry.name != "About" or child.name != "About.xml":
                        logger.warning(
                            f"Mod at {mod_path} uses non-standard About.xml path: "
                            f"{child.relative_to(mod_path)} (expected About/About.xml)"
                        )
                    return child
            break
    return None


def create_listed_mod_from_path(
    path: Path,
    target_version: str,
    local_path: Path,
    rimworld_path: Path,
    workshop_path: Path | None,
    prefer_versioned: bool = True,
    case_insensitive_about_xml: bool = True,
) -> tuple[bool, ListedMod]:
    """
    Create a ListedMod object from the given path.

    :param path: The path to the mod. Must be the mod's root directory.
    :param target_version: The version of RimWorld to target.
    :param local_path: The path to the local mod.
    :param rimworld_path: The path to the RimWorld mods folder.
    :param workshop_path: The path to the workshop folder.
    :param prefer_versioned: When True, ByVersion keys override base values
        (non-additive). When False, ByVersion keys are ignored.
    :param case_insensitive_about_xml: When True, use case-insensitive About.xml
        lookup. When False, require exact "About/About.xml" path.
    :return: A tuple containing a boolean indicating if the mod is valid and the mod object.
    """

    # Check if path is a directory
    if path.is_dir():
        about_xml_path: Path | None
        if case_insensitive_about_xml:
            about_xml_path = _find_about_xml(path)
        else:
            candidate = path / "About" / "About.xml"
            about_xml_path = candidate if candidate.exists() else None
        if about_xml_path is not None:
            success, about_mod = _create_about_mod_from_xml(
                path, about_xml_path, target_version, prefer_versioned
            )
            return success, _set_mod_type(
                about_mod, local_path, rimworld_path, workshop_path
            )

        # Check for any file with .rsc extension
        generator = path.glob("*.rsc")
        gen, _ = itertools.tee(generator, 2)

        gen1 = next(gen, None)
        gen2 = next(gen, None)

        rsc_files = list(path.glob("*.rsc"))

        # Abort if multiple .rsc files are found
        if gen2 is not None:
            logger.warning(
                f"Multiple .rsc files found in {path}. Cannot determine which file to use. Aborting parse of directory."
            )
            return False, _set_mod_type(
                ListedMod(valid=False, _mod_path=path),
                local_path,
                rimworld_path,
                workshop_path,
            )
        elif gen1 is not None:
            success, scenario_mod = _create_scenario_mod_from_rsc(path, rsc_files[0])
            return success, _set_mod_type(
                scenario_mod, local_path, rimworld_path, workshop_path
            )

        logger.warning(f"No About.xml or .rsc file found in directory: {path}")
        return False, _set_mod_type(
            ListedMod(valid=False, _mod_path=path),
            local_path,
            rimworld_path,
            workshop_path,
        )

    raise ValueError(f"Path must be a directory: {path}")


@cache
def get_dlc_packageid_appid_map() -> dict[str, str]:
    return {dlc["packageid"]: appid for appid, dlc in RIMWORLD_DLC_METADATA.items()}


def read_rules_db(
    path: Path,
) -> ExternalRulesSchema | None:
    logger.info(f"Checking Rules DB at: {path}")
    if os.path.exists(path):  # Look for cached data & load it if available
        logger.info(
            "DB exists!",
        )
        try:
            with open(path, encoding="utf-8") as f:
                json_string = f.read()
                logger.info("Reading info from rules DB")
                rule_data = msgspec.json.decode(json_string, type=ExternalRulesSchema)
                rule_data.rules = {k.lower(): v for k, v in rule_data.rules.items()}
                logger.info(f"Loaded {len(rule_data.rules)} additional rules")
                return rule_data
        except msgspec.DecodeError as e:
            logger.error(
                f"Rules DB at {path} could not be decoded: {e}. Try re-downloading the database."
            )
            return None
    else:  # Assume db_data_missing
        logger.warning("Rules DB not found at specified path.")
        return None


def write_rules_db(path: Path, external_rules: ExternalRulesSchema) -> None:
    """Writes the ExternalRulesSchema to a file. Raises an IOError/OSError if the file cannot be written.

    :param path:
    :type path: Path
    :param external_rules: _description_
    :type external_rules: ExternalRulesSchema
    :return: _description_
    :rtype: bool
    :raises: IOError, OSError
    """
    logger.info(f"Writing Rules DB to: {path}")
    try:
        with open(path, "wb") as f:
            json_string = msgspec.json.encode(external_rules)
            f.write(json_string)
            logger.info("Rules DB written successfully")
    except OSError as e:
        logger.error(f"Error writing Rules DB: {e}")
        raise


def read_steam_db(path: Path) -> SteamDbSchema | None:
    """Reads the SteamDbSchema from the json file at the given path.

    :param path: Path to the SteamDB file.
    :type path: Path
    :return: The SteamDbSchema object if successful, otherwise None.
    :rtype: SteamDbSchema | None
    """
    data = read_steam_db_bytes(path)
    return decode_steam_db(data, path) if data is not None else None


def read_steam_db_bytes(path: Path) -> bytes | None:
    """Read the undecoded SteamDB file.

    :param path: Path to the SteamDB file.
    :return: The file content, or None if the file does not exist.
    """
    logger.info(f"Checking SteamDB at: {path}")
    if not os.path.exists(path):
        logger.warning("SteamDB not found at specified path.")
        return None
    return path.read_bytes()


def decode_steam_db(data: bytes, path: Path) -> SteamDbSchema | None:
    """Decode the content of a SteamDB file.

    :param data: The file content.
    :param path: Where the content was read from, for logging.
    :return: The SteamDbSchema object if successful, otherwise None.
    """
    logger.info("Reading info from SteamDB")
    try:
        steam_db = msgspec.json.decode(data, type=SteamDbSchema)
    except msgspec.DecodeError as e:
        logger.error(
            f"SteamDB at {path} could not be decoded: {e}. Try re-downloading the database."
        )
        return None
    steam_db.database = {k.lower(): v for k, v in steam_db.database.items()}
    logger.info(
        f"Loaded {len(steam_db.database)} mods from SteamDB version: {steam_db.version}"
    )
    return steam_db


def write_steam_db(path: Path, steam_db: SteamDbSchema) -> None:
    """Writes the SteamDbSchema to a file. Raises an IOError/OSError if the file cannot be written.

    :param path:
    :type path: Path
    :param steam_db: _description_
    :type steam_db: SteamDbSchema
    :return: _description_
    :rtype: bool
    :raises: IOError, OSError
    """
    logger.info(f"Writing SteamDB to: {path}")
    try:
        with open(path, "wb") as f:
            json_string = msgspec.json.encode(steam_db)
            f.write(json_string)
            logger.info("SteamDB written successfully")
    except OSError as e:
        logger.error(f"Error writing SteamDB: {e}")
        raise

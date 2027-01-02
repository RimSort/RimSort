from collections.abc import Iterator
from contextlib import contextmanager
from typing import Literal

from PySide6.QtGui import QColor
from sqlalchemy.orm.session import Session

from app.controllers.metadata_db_controller import AuxMetadataController
from app.models.metadata.metadata_db import AuxMetadataEntry, TagsEntry
from app.models.settings import Settings
from app.utils.symbols import is_symbol


def auxdb_get_aux_db_entry(
    settings: Settings,
    path: str,
    aux_db_controller: AuxMetadataController | None = None,
    session: Session | None = None,
) -> AuxMetadataEntry | None:
    """
    # jscpd:ignore-start
        Get the AuxMetadataEntry for a given mod path from the Aux Metadata DB.

        :param settings: Settings, settings controller instance
        :param path: str, the filesystem path of the mod
        :param aux_db_controller: AuxMetadataController | None, optional aux metadata controller instance
        :param session: Session | None, optional SQLAlchemy session to use for the query; if None, a new session will be created and closed within this function
        :return: AuxMetadataEntry | None, the AuxMetadataEntry for the given path, or None if no entry exists
    # jscpd:ignore-end
    """
    local_controller = (
        aux_db_controller
        or AuxMetadataController.get_or_create_cached_instance(settings.aux_db_path)
    )
    local_session = session or local_controller.Session()
    try:
        entry = local_controller.get(
            local_session,
            path,
        )
        return entry
    finally:
        if not session:
            local_session.close()


def auxdb_get_mod_color(
    settings: Settings,
    path: str,
    aux_db_controller: AuxMetadataController | None = None,
    session: Session | None = None,
) -> QColor | None:
    """
    # jscpd:ignore-start
        Get the mod color from Aux Metadata DB.

        :param settings: Settings, settings controller instance
        :param path: str, the filesystem path of the mod
        :param aux_db_controller: AuxMetadataController | None, optional aux metadata controller instance
        :param session: Session | None, optional SQLAlchemy session to use for the query; if None, a new session will be created and closed within this function
        :return: QColor | None, Color of the mod, or None if no color
    # jscpd:ignore-end
    """
    entry = auxdb_get_aux_db_entry(settings, path, aux_db_controller, session)
    mod_color = None
    if entry:
        color_text = entry.color_hex
        if color_text is not None:
            # Only solid colors load: an unparsable value once painted black bars at startup
            parsed = QColor(color_text)
            if parsed.isValid() and color_text.startswith("#"):
                mod_color = parsed

    return mod_color


def auxdb_get_mod_symbol(
    settings: Settings,
    path: str,
    aux_db_controller: AuxMetadataController | None = None,
    session: Session | None = None,
) -> str | None:
    """
    Get the mod's symbol from Aux Metadata DB.

    :param settings: Settings, settings controller instance
    :param path: str, the filesystem path of the mod
    :param aux_db_controller: AuxMetadataController | None, optional aux metadata controller instance
    :param session: Session | None, optional SQLAlchemy session to use for the query; if None, a new session will be created and closed within this function
    :return: str | None, the symbol's identifier, or None when the mod carries none
    """
    entry = auxdb_get_aux_db_entry(settings, path, aux_db_controller, session)
    if entry is None:
        return None
    # An identifier this build does not know reads as no symbol
    return entry.symbol if is_symbol(entry.symbol or "") else None


def auxdb_get_mod_user_notes(
    settings: Settings,
    path: str,
    aux_db_controller: AuxMetadataController | None = None,
    session: Session | None = None,
) -> str:
    """
    # jscpd:ignore-start
        Get the user notes for a mod from Aux Metadata DB.

        :param settings: Settings, settings controller instance
        :param path: str, the filesystem path of the mod
        :param aux_db_controller: AuxMetadataController | None, optional aux metadata controller instance
        :param session: Session | None, optional SQLAlchemy session to use for the query; if None, a new session will be created and closed within this function
        :return: str, User notes for the mod, or empty string if no notes
    # jscpd:ignore-end
    """
    entry = auxdb_get_aux_db_entry(settings, path, aux_db_controller, session)
    user_notes = ""
    if entry:
        user_notes = entry.user_notes

    return user_notes


def auxdb_get_mod_warning_toggled(
    settings: Settings,
    path: str,
    aux_db_controller: AuxMetadataController | None = None,
    session: Session | None = None,
) -> bool:
    """
    Get the warning_toggled status for a mod from Aux Metadata DB.

    :param settings: Settings, settings controller instance
    :param path: str, the filesystem path of the mod
    :param aux_db_controller: AuxMetadataController | None, optional aux metadata controller instance
    :param session: Session | None, optional SQLAlchemy session to use for the query; if None, a new session will be created and closed within this function
    :return: bool, Warning toggled status for the mod
    """
    entry = auxdb_get_aux_db_entry(settings, path, aux_db_controller, session)
    warning_toggled = False
    if entry:
        warning_toggled = entry.ignore_warnings

    return warning_toggled


def auxdb_get_ignored_issues(
    settings: Settings,
    path: str,
    aux_db_controller: AuxMetadataController | None = None,
    session: Session | None = None,
) -> set[str]:
    """The kinds of issue a mod has ignored one by one, from the Aux
    Metadata DB; a mod without a row has ignored none. A session may be
    given to read in, as the other readers of a mod's row take one."""
    entry = auxdb_get_aux_db_entry(settings, path, aux_db_controller, session)
    return set(entry.ignored_issues.split()) if entry is not None else set()


@contextmanager
def _aux_entry_written(
    settings: Settings,
    path: str,
    aux_db_controller: AuxMetadataController | None,
    session: Session | None,
) -> Iterator[AuxMetadataEntry]:
    """A mod's entry, created where the database has none for it, to be
    written to and committed at the end of the block."""
    controller = (
        aux_db_controller
        or AuxMetadataController.get_or_create_cached_instance(settings.aux_db_path)
    )
    own_session = session or controller.Session()
    try:
        entry = controller.get_or_create(own_session, path)
        yield entry
        own_session.commit()
    finally:
        if not session:
            own_session.close()


def auxdb_update_ignored_issues(
    settings: Settings,
    path: str,
    issues: set[str],
    aux_db_controller: AuxMetadataController | None = None,
    session: Session | None = None,
) -> None:
    """Keep the kinds of issue a mod ignores from now on in the Aux
    Metadata DB, joined by spaces; a mod without a row is given one."""
    with _aux_entry_written(settings, path, aux_db_controller, session) as entry:
        entry.ignored_issues = " ".join(sorted(issues))


def auxdb_update_mod_color(
    settings: Settings,
    path: str,
    color: QColor | None,
    aux_db_controller: AuxMetadataController | None = None,
    session: Session | None = None,
) -> None:
    """
        Update the mod color in the Aux Metadata DB.

        :param settings: Settings, settings controller instance
        :param path: str, the filesystem path of the mod
        :param color: QColor | None, the new color to set for the mod, or None to clear the color
    # jscpd:ignore-start
        :param aux_db_controller: AuxMetadataController, the aux metadata controller instance to use for the update
        :param session: Session | None, optional SQLAlchemy session to use for the update; if None, a new session will be created and closed within this function
    """
    local_controller = (
        aux_db_controller
        or AuxMetadataController.get_or_create_cached_instance(settings.aux_db_path)
    )

    local_session = session or local_controller.Session()
    try:
        # jscpd:ignore-end
        # Only solid colors are stored: a gradient's name() is whole CSS and painted black bars
        color_hex = color.name() if color and color.name().startswith("#") else None
        # An update on a missing row is a silent no-op, so the entry is created when needed
        entry = local_controller.get_or_create(local_session, path)
        entry.color_hex = color_hex
        local_session.commit()
    finally:
        if not session:
            local_session.close()


def auxdb_update_all_mod_colors(
    settings: Settings,
    path_color_mapping: dict[str, QColor | None],
    aux_db_controller: AuxMetadataController | None = None,
    session: Session | None = None,
) -> None:
    """
    Update the mod colors in the Aux Metadata DB for multiple mods.

    :param settings: Settings, settings controller instance
    :param path_color_mapping: dict[str, QColor | None], a mapping of mod paths to their new colors (or None to clear the color)
    :param aux_db_controller: AuxMetadataController, the aux metadata controller instance to use for the update
    :param session: Session | None, optional SQLAlchemy session to use for the update; if None, a new session will be created and closed within this function
    """
    local_controller = (
        aux_db_controller
        or AuxMetadataController.get_or_create_cached_instance(settings.aux_db_path)
    )

    local_session = session or local_controller.Session()
    try:
        # A mod without a row is added first, since bulk_update_mappings touches existing rows only
        paths = list(path_color_mapping.keys())
        existing = {
            p
            for (p,) in local_session.query(AuxMetadataEntry.path)
            .filter(AuxMetadataEntry.path.in_(paths))
            .all()
        }
        for path in paths:
            if path not in existing:
                local_session.add(AuxMetadataEntry(path=path))
        local_session.flush()
        updates = [
            {
                "path": path,
                # Only solid colors are stored: gradient CSS painted black bars on a repolished row
                "color_hex": (
                    color.name() if color and color.name().startswith("#") else None
                ),
            }
            for path, color in path_color_mapping.items()
        ]
        local_session.bulk_update_mappings(AuxMetadataEntry.__mapper__, updates)
        local_session.commit()
    finally:
        if not session:
            local_session.close()


def auxdb_update_mod_symbols(
    settings: Settings,
    path_symbol_mapping: dict[str, str | None],
    aux_db_controller: AuxMetadataController | None = None,
) -> None:
    """
    Set or clear the symbols of mods in the Aux Metadata DB in one pass.

    :param settings: Settings, settings controller instance
    :param path_symbol_mapping: dict[str, str | None], each mod's new symbol, or None to clear it
    :param aux_db_controller: AuxMetadataController | None, the aux metadata controller instance to use for the update
    """
    controller = _get_aux_controller(settings, aux_db_controller)
    with controller.Session() as db_session:
        # A mod without a row gets one: an update on a missing row would silently do nothing
        for path, symbol in path_symbol_mapping.items():
            entry = controller.get_or_create(db_session, path)
            entry.symbol = symbol if is_symbol(symbol or "") else None
        db_session.commit()


def auxdb_get_mod_tags(
    settings: Settings,
    path: str,
    aux_db_controller: AuxMetadataController | None = None,
    session: Session | None = None,
) -> list[str]:
    """
    Get user-defined tags for a mod from Aux Metadata DB.
    """
    local_controller = (
        aux_db_controller
        or AuxMetadataController.get_or_create_cached_instance(settings.aux_db_path)
    )
    local_session = session or local_controller.Session()
    try:
        entry = local_controller.get(local_session, path)
        if not entry:
            return []

        return sorted(tag.tag for tag in entry.tags)
    finally:
        if not session:
            local_session.close()


def auxdb_get_all_tags(
    settings: Settings,
    aux_db_controller: AuxMetadataController | None = None,
    session: Session | None = None,
) -> list[str]:
    """
    Get all user-defined mod tags from Aux Metadata DB.
    """
    if aux_db_controller is None and not hasattr(settings, "aux_db_path"):
        return []

    local_controller = (
        aux_db_controller
        or AuxMetadataController.get_or_create_cached_instance(settings.aux_db_path)
    )
    local_session = session or local_controller.Session()
    try:
        tags = local_session.query(TagsEntry).order_by(TagsEntry.tag.asc()).all()
        return [tag.tag for tag in tags]
    finally:
        if not session:
            local_session.close()


def _normalize_tags(tags: list[str]) -> list[str]:
    return sorted({tag.strip().lower() for tag in tags if tag.strip()})


def _get_aux_controller(
    settings: Settings,
    aux_db_controller: AuxMetadataController | None = None,
) -> AuxMetadataController:
    return aux_db_controller or AuxMetadataController.get_or_create_cached_instance(
        settings.aux_db_path
    )


def _get_or_create_tag_entry(session: Session, tag_text: str) -> TagsEntry:
    tag_entry = session.query(TagsEntry).filter(TagsEntry.tag == tag_text).first()
    if tag_entry is None:
        tag_entry = TagsEntry(tag=tag_text)
        session.add(tag_entry)
        session.flush()
    return tag_entry


def _update_mod_tags(
    settings: Settings,
    path: str,
    tags: list[str] | None,
    mode: Literal["add", "replace", "remove"],
    aux_db_controller: AuxMetadataController | None = None,
    session: Session | None = None,
) -> None:
    local_controller = _get_aux_controller(settings, aux_db_controller)
    local_session = session or local_controller.Session()

    try:
        entry = local_controller.get_or_create(local_session, path)

        if mode in {"replace", "remove"}:
            entry.tags.clear()
            local_session.flush()

        if mode != "remove" and tags is not None:
            existing_tags = {tag.tag for tag in entry.tags}

            for tag_text in _normalize_tags(tags):
                if tag_text in existing_tags:
                    continue

                entry.tags.append(_get_or_create_tag_entry(local_session, tag_text))

        local_session.commit()
    finally:
        if not session:
            local_session.close()


def auxdb_add_mod_tags(
    settings: Settings,
    path: str,
    tags: list[str],
    aux_db_controller: AuxMetadataController | None = None,
    session: Session | None = None,
) -> None:
    """
    Add tags to a mod without removing existing tags.
    """
    _update_mod_tags(
        settings=settings,
        path=path,
        tags=tags,
        mode="add",
        aux_db_controller=aux_db_controller,
        session=session,
    )


def auxdb_replace_mod_tags(
    settings: Settings,
    path: str,
    tags: list[str],
    aux_db_controller: AuxMetadataController | None = None,
    session: Session | None = None,
) -> None:
    """
    Replace all tags for a mod.
    """
    _update_mod_tags(
        settings=settings,
        path=path,
        tags=tags,
        mode="replace",
        aux_db_controller=aux_db_controller,
        session=session,
    )


def auxdb_remove_mod_tags(
    settings: Settings,
    path: str,
    aux_db_controller: AuxMetadataController | None = None,
    session: Session | None = None,
) -> None:
    """
    Remove all tags from a mod.
    """
    _update_mod_tags(
        settings=settings,
        path=path,
        tags=None,
        mode="remove",
        aux_db_controller=aux_db_controller,
        session=session,
    )


def auxdb_update_all_mod_tags(
    settings: Settings,
    paths: list[str],
    tags: list[str],
    replace: bool,
) -> None:
    """
    Update tags for multiple mods.
    """
    aux_db_controller = AuxMetadataController.get_or_create_cached_instance(
        settings.aux_db_path
    )
    with aux_db_controller.Session() as aux_metadata_session:
        for path in paths:
            if replace:
                auxdb_replace_mod_tags(
                    settings,
                    path,
                    tags,
                    aux_db_controller,
                    aux_metadata_session,
                )
            else:
                auxdb_add_mod_tags(
                    settings,
                    path,
                    tags,
                    aux_db_controller,
                    aux_metadata_session,
                )


def auxdb_cleanup_unused_tags(
    settings: Settings,
    aux_db_controller: AuxMetadataController | None = None,
    session: Session | None = None,
) -> None:
    """
    Delete tags that are no longer assigned to any mod.
    """
    local_controller = _get_aux_controller(settings, aux_db_controller)
    local_session = session or local_controller.Session()

    try:
        unused_tags = local_session.query(TagsEntry).filter(~TagsEntry.mods.any()).all()
        for tag in unused_tags:
            local_session.delete(tag)
        local_session.commit()
    finally:
        if not session:
            local_session.close()

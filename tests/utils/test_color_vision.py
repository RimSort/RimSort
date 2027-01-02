"""Tests for the color vision correction.

The reference values were computed outside the module by plain
arithmetic on the published tables, then pinned here, so a slip in the
module cannot pass for the method.
"""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from unittest.mock import MagicMock

import pytest
from PySide6.QtCore import QSize
from PySide6.QtGui import QColor, QIcon, QImage, QPalette, QPixmap

from app.models.settings import Settings
from app.utils import color_vision
from app.utils.color_vision import NO_CORRECTION, correct_color

# Six deficiencies, ten colors each, as (deficiency, color, corrected)
REFERENCE = [
    ("protanopia", (255, 0, 0), (255, 184, 203)),
    ("protanopia", (0, 200, 0), (0, 143, 0)),
    ("protanopia", (0, 0, 255), (0, 59, 255)),
    ("protanopia", (128, 128, 128), (128, 128, 128)),
    ("protanopia", (255, 255, 255), (255, 255, 255)),
    ("protanopia", (0, 0, 0), (0, 0, 0)),
    ("protanopia", (200, 60, 140), (200, 151, 203)),
    ("protanopia", (239, 68, 68), (239, 178, 194)),
    ("protanopia", (16, 185, 129), (16, 135, 0)),
    ("protanopia", (255, 230, 0), (255, 238, 65)),
    ("protanomaly", (255, 0, 0), (255, 155, 177)),
    ("protanomaly", (0, 200, 0), (0, 163, 0)),
    ("protanomaly", (0, 0, 255), (0, 55, 255)),
    ("protanomaly", (128, 128, 128), (128, 128, 128)),
    ("protanomaly", (255, 255, 255), (255, 255, 255)),
    ("protanomaly", (0, 0, 0), (0, 0, 0)),
    ("protanomaly", (200, 60, 140), (200, 132, 190)),
    ("protanomaly", (239, 68, 68), (239, 154, 172)),
    ("protanomaly", (16, 185, 129), (16, 153, 0)),
    ("protanomaly", (255, 230, 0), (255, 235, 48)),
    ("deuteranopia", (255, 0, 0), (255, 112, 180)),
    ("deuteranopia", (0, 200, 0), (0, 173, 0)),
    ("deuteranopia", (0, 0, 255), (0, 94, 255)),
    ("deuteranopia", (128, 128, 128), (128, 128, 128)),
    ("deuteranopia", (255, 255, 255), (255, 255, 255)),
    ("deuteranopia", (0, 0, 0), (0, 0, 0)),
    ("deuteranopia", (200, 60, 140), (200, 110, 195)),
    ("deuteranopia", (239, 68, 68), (239, 120, 174)),
    ("deuteranopia", (16, 185, 129), (16, 165, 0)),
    ("deuteranopia", (255, 230, 0), (255, 223, 0)),
    ("deuteranomaly", (255, 0, 0), (255, 107, 162)),
    ("deuteranomaly", (0, 200, 0), (0, 178, 0)),
    ("deuteranomaly", (0, 0, 255), (0, 81, 255)),
    ("deuteranomaly", (128, 128, 128), (128, 128, 128)),
    ("deuteranomaly", (255, 255, 255), (255, 255, 255)),
    ("deuteranomaly", (0, 0, 0), (0, 0, 0)),
    ("deuteranomaly", (200, 60, 140), (200, 105, 185)),
    ("deuteranomaly", (239, 68, 68), (239, 116, 160)),
    ("deuteranomaly", (16, 185, 129), (16, 168, 22)),
    ("deuteranomaly", (255, 230, 0), (255, 226, 0)),
    ("tritanopia", (255, 0, 0), (255, 0, 0)),
    ("tritanopia", (0, 200, 0), (0, 211, 0)),
    ("tritanopia", (0, 0, 255), (0, 0, 255)),
    ("tritanopia", (128, 128, 128), (128, 128, 128)),
    ("tritanopia", (255, 255, 255), (255, 255, 255)),
    ("tritanopia", (0, 0, 0), (0, 0, 0)),
    ("tritanopia", (200, 60, 140), (200, 0, 158)),
    ("tritanopia", (239, 68, 68), (239, 0, 0)),
    ("tritanopia", (16, 185, 129), (16, 194, 84)),
    ("tritanopia", (255, 230, 0), (255, 230, 0)),
    ("tritanomaly", (255, 0, 0), (255, 0, 0)),
    ("tritanomaly", (0, 200, 0), (0, 205, 0)),
    ("tritanomaly", (0, 0, 255), (0, 0, 255)),
    ("tritanomaly", (128, 128, 128), (128, 128, 128)),
    ("tritanomaly", (255, 255, 255), (255, 255, 255)),
    ("tritanomaly", (0, 0, 0), (0, 0, 0)),
    ("tritanomaly", (200, 60, 140), (200, 37, 149)),
    ("tritanomaly", (239, 68, 68), (239, 43, 0)),
    ("tritanomaly", (16, 185, 129), (16, 189, 111)),
    ("tritanomaly", (255, 230, 0), (255, 231, 0)),
]

THEMES = Path(__file__).resolve().parents[2] / "themes"
DEUTANOPIA = "deuteranopia"


@pytest.fixture(autouse=True)
def _no_correction_afterwards(qapp: None) -> Iterator[None]:
    yield
    color_vision.set_current(NO_CORRECTION)


def _rgb(color: QColor) -> tuple[int, int, int]:
    return (color.red(), color.green(), color.blue())


@pytest.mark.parametrize(("deficiency", "rgb", "expected"), REFERENCE)
def test_a_color_comes_out_as_the_tables_say(
    deficiency: str, rgb: tuple[int, int, int], expected: tuple[int, int, int]
) -> None:
    assert _rgb(correct_color(QColor(*rgb), deficiency)) == expected


@pytest.mark.parametrize("deficiency", [NO_CORRECTION, "", "nonsense", None, 3])
def test_anything_that_is_not_a_deficiency_leaves_the_color_alone(
    deficiency: object,
) -> None:
    color = QColor(255, 0, 0)

    assert correct_color(color, deficiency) is color  # type: ignore[arg-type]


def test_the_alpha_travels_with_the_color() -> None:
    corrected = correct_color(QColor(255, 0, 0, 40), DEUTANOPIA)

    assert corrected.alpha() == 40
    assert _rgb(corrected) == (255, 112, 180)


def test_an_invalid_color_is_handed_back_as_it_is() -> None:
    color = QColor()

    assert correct_color(color, DEUTANOPIA) is color


def test_a_color_is_worked_out_once_and_then_remembered(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    color = QColor(10, 200, 30)
    expected = _rgb(correct_color(color, DEUTANOPIA))

    def refuse(*_args: object) -> int:
        raise AssertionError("the color was worked out a second time")

    monkeypatch.setattr(color_vision, "_corrected_rgba", refuse)

    assert _rgb(correct_color(QColor(10, 200, 30), DEUTANOPIA)) == expected


def _as_the_viewer_sees(deficiency: str, color: QColor) -> tuple[float, float, float]:
    """The simulated color in linear light, cut to what a display shows."""
    channels = [
        color_vision._clip(value)
        for value in color_vision._multiply(
            color_vision._SIMULATION[deficiency],
            *(color_vision._to_linear(component / 255) for component in _rgb(color)),
        )
    ]
    return (channels[0], channels[1], channels[2])


def _apart(first: tuple[float, ...], second: tuple[float, ...]) -> float:
    return sum((a - b) ** 2 for a, b in zip(first, second)) ** 0.5


@pytest.mark.parametrize(
    "deficiency", ["protanopia", "protanomaly", "deuteranopia", "deuteranomaly"]
)
def test_a_theme_s_red_and_green_are_told_apart_after_the_correction(
    deficiency: str,
) -> None:
    red, green = QColor(220, 53, 69), QColor(40, 167, 69)
    before = _apart(
        _as_the_viewer_sees(deficiency, red), _as_the_viewer_sees(deficiency, green)
    )

    after = _apart(
        _as_the_viewer_sees(deficiency, correct_color(red, deficiency)),
        _as_the_viewer_sees(deficiency, correct_color(green, deficiency)),
    )

    # Measured: 1.72, 1.96, 5.51 and 2.07 times as far apart
    assert after > before * 1.5


def test_a_stylesheet_has_its_colors_corrected() -> None:
    shown = color_vision.correct_stylesheet(
        "QLabel { color: #ff0000; background: rgb(0, 200, 0); }", DEUTANOPIA
    )

    assert shown == ("QLabel { color: #ff70b4; background: rgb(0, 173, 0); }")


def test_selectors_comments_links_and_strings_are_left_alone() -> None:
    stylesheet = (
        "#add, QPushButton#beef { color: #ff0000; }"
        "/* #ff0000 red */"
        'QLabel { image: url(:/icons/green.png); content: "red"; }'
    )

    assert color_vision.correct_stylesheet(stylesheet, DEUTANOPIA) == (
        "#add, QPushButton#beef { color: #ff70b4; }"
        "/* #ff0000 red */"
        'QLabel { image: url(:/icons/green.png); content: "red"; }'
    )


def test_named_colors_are_corrected_and_the_other_words_are_not() -> None:
    shown = color_vision.correct_stylesheet(
        "QFrame { background: transparent; border: none; padding: 2px;"
        " color: red; outline-color: green; selection-color: White; }",
        DEUTANOPIA,
    )

    green = correct_color(QColor("green"), DEUTANOPIA).name()
    assert shown == (
        "QFrame { background: transparent; border: none; padding: 2px;"
        f" color: #ff70b4; outline-color: {green}; selection-color: White; }}"
    )


def test_a_color_the_correction_leaves_alone_keeps_its_spelling() -> None:
    shown = color_vision.correct_stylesheet(
        "QLabel { color: #A9A9A9; background-color: #808080; }", DEUTANOPIA
    )

    assert shown == "QLabel { color: #A9A9A9; background-color: #808080; }"


def test_a_translucent_color_keeps_its_alpha_and_a_short_hex_is_read() -> None:
    shown = color_vision.correct_stylesheet(
        "QFrame { background: rgba(100, 149, 237, 40); border: 1px solid #f00;"
        " color: #80ff0000; }",
        DEUTANOPIA,
    )
    cornflower = correct_color(QColor(100, 149, 237, 40), DEUTANOPIA)

    assert shown == (
        "QFrame { background: rgba("
        f"{cornflower.red()}, {cornflower.green()}, {cornflower.blue()}, 40);"
        " border: 1px solid #ff70b4; color: rgba(255, 112, 180, 128); }"
    )


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("#f00", QColor(255, 0, 0)),
        ("#80ff0000", QColor(255, 0, 0, 128)),
        ("White", QColor(255, 255, 255)),
        ("rgb(1, 2, 3)", QColor(1, 2, 3)),
        ("rgba(100, 149, 237, 40)", QColor(100, 149, 237, 40)),
        ("rgba(255, 0, 0, 0.5)", QColor(255, 0, 0, 128)),
        ("rgba(255, 0, 0, 50%)", QColor(255, 0, 0, 128)),
    ],
)
def test_the_color_a_token_names_is_read(text: str, expected: QColor) -> None:
    assert color_vision._token_color(text) == expected


def test_a_stylesheet_without_a_deficiency_is_the_same_text() -> None:
    stylesheet = "QLabel { color: #ff0000; }"

    assert color_vision.correct_stylesheet(stylesheet, NO_CORRECTION) is stylesheet


def test_a_widget_s_own_declarations_are_corrected_whole() -> None:
    """A widget's style sheet carries declarations and no rule, so every
    color in it is corrected, wherever it stands."""
    declarations = (
        "font-weight: bold; background-color: green; color: white;"
        " border: 2px solid darkgreen;"
    )

    shown = color_vision.correct_stylesheet(declarations, DEUTANOPIA)

    green = correct_color(QColor("green"), DEUTANOPIA).name()
    darkgreen = correct_color(QColor("darkgreen"), DEUTANOPIA).name()
    assert shown == (
        f"font-weight: bold; background-color: {green}; color: white;"
        f" border: 2px solid {darkgreen};"
    )
    assert color_vision.correct_stylesheet(declarations, NO_CORRECTION) is declarations


def test_a_word_that_names_no_color_is_left_as_it_is() -> None:
    declarations = "font-weight: bold; background-color: normal;"

    assert color_vision.correct_stylesheet(declarations, DEUTANOPIA) == declarations


def test_every_theme_corrects_with_only_its_colors_changed() -> None:
    a_color = color_vision._TOKEN

    for path in sorted(THEMES.glob("*/style.qss")):
        text = path.read_text(encoding="utf-8")
        shown = color_vision.correct_stylesheet(text, DEUTANOPIA)

        assert shown != text, path
        assert shown.count("{") == text.count("{"), path
        assert shown.count("}") == text.count("}"), path
        without_colors = a_color.sub("", text)
        assert a_color.sub("", shown) == without_colors, path
        for token in a_color.findall(shown):
            for part in token:
                if part.startswith(("#", "rgb")):
                    assert QColor(part).isValid(), (path, part)


def _colors_in(text: str) -> list[QColor]:
    """Every color a piece of stylesheet names, in order."""
    found = []
    for token in color_vision._TOKEN.finditer(text):
        if token.lastgroup in ("hex", "function") or (
            token.lastgroup == "name" and token.group(0).lower() in color_vision._NAMED
        ):
            found.append(QColor(token.group(0)))
    return found


def test_a_theme_s_colors_come_out_as_the_color_form_says() -> None:
    text = (THEMES / "RimPy" / "style.qss").read_text(encoding="utf-8")
    shown = color_vision.correct_stylesheet(text, DEUTANOPIA)

    before, after = _colors_in(text), _colors_in(shown)
    assert len(before) > 200
    assert len(before) == len(after)
    assert after == [correct_color(color, DEUTANOPIA) for color in before]


def _image(pixels: list[list[tuple[int, int, int, int]]]) -> QImage:
    height, width = len(pixels), len(pixels[0])
    image = QImage(width, height, QImage.Format.Format_ARGB32)
    for y, row in enumerate(pixels):
        for x, pixel in enumerate(row):
            image.setPixelColor(x, y, QColor(*pixel))
    return image


def _pixels(image: QImage) -> list[list[tuple[int, int, int, int]]]:
    return [
        [
            (
                image.pixelColor(x, y).red(),
                image.pixelColor(x, y).green(),
                image.pixelColor(x, y).blue(),
                image.pixelColor(x, y).alpha(),
            )
            for x in range(image.width())
        ]
        for y in range(image.height())
    ]


def test_an_image_has_every_pixel_corrected_and_stays_as_it_was() -> None:
    source = _image(
        [
            [(255, 0, 0, 255), (128, 128, 128, 255), (0, 0, 255, 0)],
            [(255, 0, 0, 40), (0, 200, 0, 255), (90, 60, 30, 255)],
        ]
    )
    brown = _rgb(correct_color(QColor(90, 60, 30), DEUTANOPIA))

    shown = color_vision.correct_image(source, DEUTANOPIA)

    assert _pixels(shown) == [
        [(255, 112, 180, 255), (128, 128, 128, 255), (0, 0, 255, 0)],
        [(255, 112, 180, 40), (0, 173, 0, 255), (*brown, 255)],
    ]
    assert _pixels(source)[0][0] == (255, 0, 0, 255)


def test_an_image_in_another_format_is_corrected_too() -> None:
    source = QImage(2, 1, QImage.Format.Format_RGB32)
    source.fill(QColor(255, 0, 0))

    shown = color_vision.correct_image(source, DEUTANOPIA)

    assert shown.format() == QImage.Format.Format_ARGB32
    assert _rgb(shown.pixelColor(0, 0)) == (255, 112, 180)


def test_an_image_without_a_deficiency_is_the_same_image() -> None:
    source = _image([[(255, 0, 0, 255)]])

    assert color_vision.correct_image(source, NO_CORRECTION) is source


def test_each_color_of_an_image_is_worked_out_once(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    source = QImage(64, 64, QImage.Format.Format_ARGB32)
    source.fill(QColor(255, 0, 0))
    worked: list[int] = []
    work_out = color_vision._corrected_rgba

    def counting(deficiency: str, rgba: int) -> int:
        worked.append(rgba)
        return work_out(deficiency, rgba)

    monkeypatch.setattr(color_vision, "_corrected_rgba", counting)

    shown = color_vision.correct_image(source, DEUTANOPIA)

    assert worked == [QColor(255, 0, 0).rgba()]
    assert shown.pixelColor(63, 63) == QColor(255, 112, 180)
    assert shown.pixelColor(0, 0) == QColor(255, 112, 180)
    assert source.pixelColor(0, 0) == QColor(255, 0, 0)


def _icon_of(color: QColor, size: QSize | None = None) -> QIcon:
    pixmap = QPixmap(size or QSize(16, 16))
    pixmap.fill(color)
    return QIcon(pixmap)


def test_an_icon_is_corrected_at_every_size_it_carries() -> None:
    icon = _icon_of(QColor(255, 0, 0))

    shown = color_vision.correct_icon(icon, DEUTANOPIA)

    assert icon.availableSizes() == shown.availableSizes()
    for size in shown.availableSizes():
        image = shown.pixmap(size).toImage()
        assert _rgb(image.pixelColor(image.width() // 2, image.height() // 2)) == (
            255,
            112,
            180,
        )


def test_an_icon_is_corrected_once_per_deficiency_and_remembered() -> None:
    icon = _icon_of(QColor(0, 200, 0))

    first = color_vision.correct_icon(icon, DEUTANOPIA)
    second = color_vision.correct_icon(icon, DEUTANOPIA)

    assert first is second
    assert first is not color_vision.correct_icon(icon, "protanopia")
    assert color_vision.correct_icon(icon, NO_CORRECTION) is icon
    assert color_vision.correct_icon(QIcon(), DEUTANOPIA).isNull()


def test_a_real_status_icon_is_corrected_pixel_for_pixel() -> None:
    path = (
        Path(color_vision.__file__).resolve().parents[2]
        / "themes"
        / "default-icons"
        / "error.png"
    )
    if not path.exists():
        pytest.skip("the bundled icons are not beside this source tree")
    image = QImage(str(path))
    solid = [
        (x, y)
        for y in range(image.height())
        for x in range(image.width())
        if image.pixelColor(x, y).alpha() == 255
    ]
    assert solid

    shown = color_vision.correct_image(image, DEUTANOPIA)

    assert shown.size() == image.size()
    x, y = solid[0]
    assert shown.pixelColor(x, y) == correct_color(image.pixelColor(x, y), DEUTANOPIA)
    assert any(shown.pixelColor(x, y) != image.pixelColor(x, y) for x, y in solid)


def test_a_palette_has_every_role_corrected_and_is_otherwise_the_same() -> None:
    palette = QPalette()
    palette.setColor(QPalette.ColorRole.Window, QColor(255, 0, 0))

    shown = color_vision.correct_palette(palette, DEUTANOPIA)

    for group in color_vision._COLOR_GROUPS:
        for role in color_vision._COLOR_ROLES:
            assert shown.color(group, role) == correct_color(
                palette.color(group, role), DEUTANOPIA
            )
    assert color_vision.correct_palette(palette, NO_CORRECTION) is palette


def test_an_explicit_palette_has_every_color_marked_as_set_and_keeps_them() -> None:
    palette = QPalette()
    palette.setColor(QPalette.ColorRole.Window, QColor(255, 0, 0))
    assert not palette.isBrushSet(QPalette.ColorGroup.Active, QPalette.ColorRole.Link)

    explicit = color_vision.explicit_palette(palette)

    for group in color_vision._COLOR_GROUPS:
        for role in color_vision._COLOR_ROLES:
            assert explicit.isBrushSet(group, role)
            assert explicit.color(group, role) == palette.color(group, role)
    assert not palette.isBrushSet(QPalette.ColorGroup.Active, QPalette.ColorRole.Link)


def test_the_short_forms_follow_the_deficiency_in_effect(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    red = QColor(255, 0, 0)
    monkeypatch.setattr(color_vision, "_ICONS", {})

    color_vision.set_current(DEUTANOPIA)

    assert color_vision.current() == DEUTANOPIA
    assert _rgb(color_vision.shown_color(red)) == (255, 112, 180)
    assert color_vision.shown_stylesheet("a { color: red; }") == "a { color: #ff70b4; }"
    icon = color_vision.shown_icon(_icon_of(red))
    assert _rgb(icon.pixmap(QSize(16, 16)).toImage().pixelColor(8, 8)) == (
        255,
        112,
        180,
    )


@pytest.mark.parametrize("value", ["nonsense", "", None, MagicMock()])
def test_anything_that_is_not_a_deficiency_switches_the_correction_off(
    value: object,
) -> None:
    color_vision.set_current(DEUTANOPIA)

    color_vision.set_current(value)

    assert color_vision.current() == NO_CORRECTION
    assert color_vision.shown_color(QColor(255, 0, 0)) == QColor(255, 0, 0)


def test_the_installed_follower_tracks_the_settings(
    fresh_event_bus: None, mock_app_info: None
) -> None:
    settings = Settings()
    follower = color_vision.install_color_vision(settings)

    assert color_vision.current() == NO_CORRECTION
    settings.color_vision_deficiency = "tritanopia"
    assert color_vision.current() == "tritanopia"
    settings.color_vision_deficiency = NO_CORRECTION
    assert color_vision.current() == NO_CORRECTION
    follower.deleteLater()

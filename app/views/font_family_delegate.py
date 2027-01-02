"""The rows of the font family list.

Qt's own font box draws each font's name in that font and a sample of
the other writing systems it covers, and sets the same font-format
symbol before every name. RimSort's rows keep the first two and leave
the symbol out, since it reads the same on nearly every font.
"""

from __future__ import annotations

from PySide6.QtCore import QLocale, QModelIndex, QPersistentModelIndex, QRect, QSize, Qt
from PySide6.QtGui import (
    QFont,
    QFontDatabase,
    QFontInfo,
    QFontMetrics,
    QFontMetricsF,
    QPainter,
)
from PySide6.QtWidgets import (
    QAbstractItemDelegate,
    QStyle,
    QStyleOptionViewItem,
    QWidget,
)

# Qt's font box draws its names at half again the size of the list's own font
_NAME_SCALE = (3, 2)

_SCRIPT_SYSTEMS: dict[QLocale.Script, QFontDatabase.WritingSystem] = {
    QLocale.Script.ArabicScript: QFontDatabase.WritingSystem.Arabic,
    QLocale.Script.CyrillicScript: QFontDatabase.WritingSystem.Cyrillic,
    QLocale.Script.GurmukhiScript: QFontDatabase.WritingSystem.Gurmukhi,
    QLocale.Script.SimplifiedHanScript: QFontDatabase.WritingSystem.SimplifiedChinese,
    QLocale.Script.TraditionalHanScript: QFontDatabase.WritingSystem.TraditionalChinese,
    QLocale.Script.LatinScript: QFontDatabase.WritingSystem.Latin,
    QLocale.Script.ArmenianScript: QFontDatabase.WritingSystem.Armenian,
    QLocale.Script.BengaliScript: QFontDatabase.WritingSystem.Bengali,
    QLocale.Script.DevanagariScript: QFontDatabase.WritingSystem.Devanagari,
    QLocale.Script.GeorgianScript: QFontDatabase.WritingSystem.Georgian,
    QLocale.Script.GreekScript: QFontDatabase.WritingSystem.Greek,
    QLocale.Script.GujaratiScript: QFontDatabase.WritingSystem.Gujarati,
    QLocale.Script.HebrewScript: QFontDatabase.WritingSystem.Hebrew,
    QLocale.Script.JapaneseScript: QFontDatabase.WritingSystem.Japanese,
    QLocale.Script.KhmerScript: QFontDatabase.WritingSystem.Khmer,
    QLocale.Script.KannadaScript: QFontDatabase.WritingSystem.Kannada,
    QLocale.Script.KoreanScript: QFontDatabase.WritingSystem.Korean,
    QLocale.Script.LaoScript: QFontDatabase.WritingSystem.Lao,
    QLocale.Script.MalayalamScript: QFontDatabase.WritingSystem.Malayalam,
    QLocale.Script.MyanmarScript: QFontDatabase.WritingSystem.Myanmar,
    QLocale.Script.TamilScript: QFontDatabase.WritingSystem.Tamil,
    QLocale.Script.TeluguScript: QFontDatabase.WritingSystem.Telugu,
    QLocale.Script.ThaanaScript: QFontDatabase.WritingSystem.Thaana,
    QLocale.Script.ThaiScript: QFontDatabase.WritingSystem.Thai,
    QLocale.Script.TibetanScript: QFontDatabase.WritingSystem.Tibetan,
    QLocale.Script.SinhalaScript: QFontDatabase.WritingSystem.Sinhala,
    QLocale.Script.SyriacScript: QFontDatabase.WritingSystem.Syriac,
    QLocale.Script.OriyaScript: QFontDatabase.WritingSystem.Oriya,
    QLocale.Script.OghamScript: QFontDatabase.WritingSystem.Ogham,
    QLocale.Script.RunicScript: QFontDatabase.WritingSystem.Runic,
    QLocale.Script.NkoScript: QFontDatabase.WritingSystem.Nko,
}

_ANY = QFontDatabase.WritingSystem.Any
# The places in Qt's own order of the writing systems that its choice of a sample turns on
_CYRILLIC = QFontDatabase.WritingSystem.Cyrillic.value
_ARMENIAN = QFontDatabase.WritingSystem.Armenian.value
_VIETNAMESE = QFontDatabase.WritingSystem.Vietnamese.value
_CHINESE = QFontDatabase.WritingSystem.SimplifiedChinese.value
_KOREAN = QFontDatabase.WritingSystem.Korean.value


def _locale_system() -> QFontDatabase.WritingSystem:
    """The writing system of the first language the system is shown in."""
    languages = QLocale.system().uiLanguages()
    if languages:
        script = QLocale(languages[0]).script()
    else:
        script = QLocale.system().script()
    return _SCRIPT_SYSTEMS.get(script, _ANY)


def system_of_font(font: QFont) -> tuple[QFontDatabase.WritingSystem, bool]:
    """(writing system, whether the font also writes Latin): the one
    system a sample is shown for after the name, or Any where the name
    alone shows enough of the font."""
    systems = [
        system
        for system in QFontDatabase.writingSystems(font.family())
        if system != QFontDatabase.WritingSystem.Vietnamese
    ]
    # Vietnamese is Latin with many signs, and the name already shows the Latin
    has_latin = QFontDatabase.WritingSystem.Latin in systems
    systems = [
        system for system in systems if system != QFontDatabase.WritingSystem.Latin
    ]
    if not systems:
        return _ANY, has_latin
    locale = _locale_system()
    if locale in systems:
        return locale, has_latin
    simplified = QFontDatabase.WritingSystem.SimplifiedChinese
    traditional = QFontDatabase.WritingSystem.TraditionalChinese
    if locale == traditional and simplified in systems:
        return simplified, has_latin
    if locale == simplified and traditional in systems:
        return traditional, has_latin
    system = systems[-1]
    if not has_latin:
        # A name written in nothing the list can show needs its sample
        return system, has_latin
    one_system = len(systems) == 1 and system.value > _CYRILLIC
    two_near_systems = len(systems) <= 2 and _ARMENIAN < system.value < _VIETNAMESE
    few_east_asian = len(systems) <= 5 and _CHINESE <= system.value <= _KOREAN
    if one_system or two_near_systems or few_east_asian:
        return system, has_latin
    return _ANY, has_latin


class FontFamilyDelegate(QAbstractItemDelegate):
    """Paints a font's name in that font at half again the list's size,
    then a sample of the one other writing system worth showing."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)

    @staticmethod
    def name_font(base: QFont, family: str) -> QFont:
        """The font the name is drawn in: the list's own font at half
        again its size, in the family's typeface where it writes Latin."""
        font = QFont(base)
        numerator, denominator = _NAME_SCALE
        font.setPointSize(QFontInfo(base).pointSize() * numerator // denominator)
        own = QFont(font)
        own.setFamilies([family])
        _system, has_latin = system_of_font(own)
        return own if has_latin else font

    def paint(
        self,
        painter: QPainter,
        option: QStyleOptionViewItem,
        index: QModelIndex | QPersistentModelIndex,
    ) -> None:
        text = str(index.data(Qt.ItemDataRole.DisplayRole) or "")
        name_font = self.name_font(option.font, text)
        own = QFont(name_font)
        own.setFamilies([text])
        system, _has_latin = system_of_font(own)
        rect = QRect(option.rect)
        # One line of text, standing in the middle of the row and on the side the layout reads from
        single = int(Qt.TextFlag.TextSingleLine)
        line = int(Qt.AlignmentFlag.AlignVCenter) | single
        align = int(QStyle.visualAlignment(option.direction, option.displayAlignment))
        painter.save()
        if option.state & QStyle.StateFlag.State_Selected:
            painter.setBrush(option.palette.highlight())
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawRect(rect)
            painter.setPen(option.palette.highlightedText().color())
        painter.setFont(name_font)
        if QFontMetricsF(name_font).ascent() > rect.height():
            # A taller font would lose the top of its name, so the name sits on the bottom
            bounds = QFontMetricsF(name_font).tightBoundingRect(text)
            text_rect = QRect(rect)
            text_rect.setHeight(
                text_rect.height() + round(rect.height() - bounds.height())
            )
            painter.drawText(
                text_rect, int(Qt.AlignmentFlag.AlignBottom) | single | align, text
            )
        else:
            painter.drawText(rect, line | align, text)
        if system != _ANY:
            painter.setFont(own)
            taken = painter.fontMetrics().horizontalAdvance(text + "  ")
            rest = QRect(rect)
            if option.direction == Qt.LayoutDirection.RightToLeft:
                rest.setRight(rect.right() - taken)
            else:
                rest.setLeft(rect.left() + taken)
            painter.drawText(
                rest, line | align, QFontDatabase.writingSystemSample(system)
            )
        painter.restore()

    def sizeHint(
        self, option: QStyleOptionViewItem, index: QModelIndex | QPersistentModelIndex
    ) -> QSize:
        text = str(index.data(Qt.ItemDataRole.DisplayRole) or "")
        font = QFont(option.font)
        numerator, denominator = _NAME_SCALE
        font.setPointSize(QFontInfo(option.font).pointSize() * numerator // denominator)
        metrics = QFontMetrics(font)
        return QSize(metrics.horizontalAdvance(text), metrics.height())

from PySide6.QtCore import QLocale, Qt, Signal
from PySide6.QtWidgets import (
    QDialog,
    QLabel,
    QProgressBar,
    QPushButton,
    QStyleFactory,
    QVBoxLayout,
    QWidget,
)

from app.utils.steam.steamworks.resubscribe import ResubscribeStatus


class _LabelledProgressBar(QProgressBar):
    """A progress bar that shows its label as it is.

    ``setFormat`` would replace ``%p``, ``%v`` and ``%m``, which names can contain.
    """

    def __init__(self) -> None:
        super().__init__()
        self._label = ""

    def set_label(self, label: str) -> None:
        """Show a label, cut off if it does not fit."""
        self._label = self.fontMetrics().elidedText(
            label, Qt.TextElideMode.ElideRight, self.width() - 24
        )
        self.update()

    def text(self) -> str:
        """Return the text to draw on the bar."""
        return self._label


class ResubscribeDialog(QDialog):
    """Shows how far a resubscribe is, and lets the user stop it.

    Dismissing the dialog in any way counts as using its button.
    """

    stop_requested = Signal()

    def __init__(self, parent: QWidget | None = None) -> None:
        """
        :param parent: The window to stay on top of.
        """
        super().__init__(parent)
        # Themes set the background of dialogs with this name
        self.setObjectName("dialogue")
        self.setWindowTitle(self.tr("Resubscribing to mods"))
        self.setMinimumWidth(460)

        self.progress_bar = _LabelledProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        # Without a theme, some platforms draw the text beside the bar, or not at all
        style = QStyleFactory.create("Fusion")
        style.setParent(self.progress_bar)
        self.progress_bar.setStyle(style)

        text = QLabel(
            self.tr(
                "Steam is downloading mods again, which can take several minutes. If "
                "you stop, mods that were not reached yet are left as they are."
            )
        )
        text.setWordWrap(True)
        self.stop_button = QPushButton(self.tr("Stop"))
        self.stop_button.clicked.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)
        layout.addWidget(text)
        layout.addWidget(self.progress_bar)
        layout.addWidget(self.stop_button, alignment=Qt.AlignmentFlag.AlignRight)

    def update_status(self, status: ResubscribeStatus, mod_name: str | None) -> None:
        """Show how far the resubscribe is.

        :param status: The status to show.
        :param mod_name: The name of the mod being worked on, if known.
        """
        if not status.number:
            text = self.tr("Connecting to Steam...")
        elif status.is_downloading:
            text = self.tr("Downloading {number} of {total}")
        else:
            text = self.tr("Resubscribing {number} of {total}")
        text = text.format(number=status.number, total=status.total)
        if status.download_size:
            downloaded, size = (
                QLocale().formattedDataSize(
                    count, 0, QLocale.DataSizeFormat.DataSizeTraditionalFormat
                )
                for count in (status.downloaded, status.download_size)
            )
            size = self.tr("{downloaded} of {size}").format(
                downloaded=downloaded, size=size
            )
            # Before the name, which may be cut off
            text = f"{text} ({size})"
        if mod_name:
            text = f"{text}: {' '.join(mod_name.split())}"
        self.progress_bar.set_label(text)
        self.progress_bar.setValue(int(status.fraction * 100))

    def reject(self) -> None:
        """Ask to stop. The dialog stays until that is done."""
        self.stop_button.setEnabled(False)
        self.stop_button.setText(self.tr("Stopping..."))
        self.stop_requested.emit()

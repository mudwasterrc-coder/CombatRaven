import sys
from pathlib import Path

from PySide6.QtWidgets import QApplication

from combat_raven.models.combat import Combat
from combat_raven.repositories.combat_repository import CombatRepository
from combat_raven.storage.participant_storage import ParticipantStorage
from combat_raven.ui.main_window import MainWindow
from combat_raven.ui.theme import apply_theme


def main() -> None:
    app = QApplication(sys.argv)
    apply_theme(app)

    window = build_window(Path.home() / "CombatRaven")
    window.show()

    sys.exit(app.exec())


def build_window(data_dir: Path) -> MainWindow:
    """
    Builds the main application window with an empty combat.
    """
    participant_storage = ParticipantStorage(data_dir / "participants.json")

    combat = Combat()
    repository = CombatRepository(data_dir / "encounters")
    participant_storage = ParticipantStorage(data_dir / "participants.json")

    return MainWindow(
        combat,
        repository,
        participant_storage=participant_storage,
    )

if __name__ == "__main__":
    main()
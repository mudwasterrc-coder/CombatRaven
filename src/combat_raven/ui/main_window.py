from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QMessageBox,
    QInputDialog
)
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QIcon

from combat_raven.storage.participant_storage import ParticipantStorage
from combat_raven.ui.library_dialog import LibraryDialog
from combat_raven.ui.theme import RAVEN_LOGO
from combat_raven.models.combat import Combat
from combat_raven.models.combatant import Combatant
from combat_raven.ui.combatant_widget import CombatantWidget
from combat_raven.ui.combatant_dialog import CombatantDialog
from combat_raven.ui.combatants_container import CombatantsContainer
from combat_raven.repositories.combat_repository import CombatRepository
from combat_raven.ui.open_combat_dialog import OpenCombatDialog
from combat_raven.ui.new_combat_dialog import NewCombatDialog
from combat_raven.ui.unsaved_changes_dialog import UnsavedChangesDialog
from combat_raven.ui.concentration_dialog import ConcentrationDialog
from combat_raven.models.participant_template import ParticipantTemplate
from combat_raven.storage.participant_storage import ParticipantStorage


class MainWindow(QMainWindow):
    """
    Main application window for Combat Raven.
    """

    def __init__(
            self,
            combat: Combat,
            combat_repository: CombatRepository | None = None,
            participant_storage: ParticipantStorage | None = None,
        ) -> None:
        super().__init__()

        self.combat = combat
        self.combat_repository = combat_repository
        self.participant_storage = participant_storage
        self.has_unsaved_changes = False

        self.setWindowTitle("Combat Raven")
        self.resize(1000, 700)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout(central_widget)

        self.logo_label = QLabel()
        self.logo_label.setPixmap(QIcon(str(RAVEN_LOGO)).pixmap(QSize(36, 36)))
        self.title_label = QLabel("Combat Raven")
        self.round_label = QLabel()
        self.current_turn_label = QLabel()
        self.status_label = QLabel()
        self.combatants_scroll_area = QScrollArea()
        self.combatants_scroll_area.setWidgetResizable(True)
        self.combatants_container = CombatantsContainer()
        self.combatants_layout = QVBoxLayout(
            self.combatants_container
        )
        self.combatants_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.combatants_scroll_area.setWidget(
            self.combatants_container
        )

        self.combatants_container.drop_requested.connect(
            self.move_combatant
        )

        self.end_turn_button = QPushButton("END TURN")
        self.add_combatant_button = QPushButton("ADD COMBATANT")
        self.from_library_button = QPushButton("FROM LIBRARY")
        self.from_library_button.clicked.connect(self.open_library_dialog)
        self.save_combat_button = QPushButton("SAVE COMBAT")
        self.save_combat_button.clicked.connect(
            self.save_combat
        )
        self.open_combat_button = QPushButton("OPEN ENCOUNTER")
        self.open_combat_button.clicked.connect(
            self.open_combat
        )
        self.add_combatant_button.clicked.connect(
            self.open_combatant_dialog
        )

        self.end_turn_button.clicked.connect(self.end_turn)
        self.sort_by_initiative_button = QPushButton("SORT BY INITIATIVE")
        self.sort_by_initiative_button.clicked.connect(
            self.sort_by_initiative
        )
        self.new_combat_button = QPushButton("NEW ENCOUNTER")
        self.new_combat_button.clicked.connect(
            self.new_combat
        )
        self.start_combat_button = QPushButton("START COMBAT")
        self.start_combat_button.clicked.connect(self.start_combat)

        # Names used by the Raven night theme
        self.title_label.setObjectName("appTitle")
        self.end_turn_button.setObjectName("primaryButton")
        self.round_label.setObjectName("roundLabel")
        self.current_turn_label.setObjectName("currentTurnLabel")

        header_bar = QHBoxLayout()
        header_bar.addWidget(self.logo_label)
        header_bar.addWidget(self.title_label)
        header_bar.addStretch()
        header_bar.addWidget(self.new_combat_button)
        header_bar.addWidget(self.open_combat_button)
        header_bar.addWidget(self.save_combat_button)

        turn_bar = QHBoxLayout()
        turn_bar.addWidget(self.round_label)
        turn_bar.addWidget(self.current_turn_label)
        turn_bar.addStretch()
        turn_bar.addWidget(self.sort_by_initiative_button)
        turn_bar.addWidget(self.from_library_button)
        turn_bar.addWidget(self.add_combatant_button)
        turn_bar.addWidget(self.start_combat_button)
        turn_bar.addWidget(self.end_turn_button)

        layout.addLayout(header_bar)
        layout.addLayout(turn_bar)
        layout.addWidget(self.combatants_scroll_area)
        layout.addWidget(self.status_label)

        self.refresh()

    def refresh(self) -> None:
        """
        Refreshes the combat information displayed by the UI.
        """
        self.round_label.setText(
            f"ROUND {self.combat.current_round}"
        )

        while self.combatants_layout.count():
            item = self.combatants_layout.takeAt(0)

            if item.widget():
                item.widget().deleteLater()

        source_names = {
            combatant.id: combatant.name
            for combatant in self.combat.combatants
        }

        for combatant in self.combat.combatants:
            widget = CombatantWidget(
                combatant,
                is_current=(
                    self.combat.started and
                    combatant is self.combat.current_combatant
                ),
                source_names=source_names,
                concentrating_on=self.combat.concentration_names_of(combatant),
            )

            widget.remove_requested.connect(
                self.remove_combatant
            )

            widget.edit_requested.connect(
                self.edit_combatant
            )

            widget.save_to_library_requested.connect(
                self.save_to_library
            )

            widget.move_requested.connect(
                self.move_combatant
            )

            widget.changed.connect(
                self._mark_unsaved_changes
            )

            widget.drop_concentration_requested.connect(
                self.drop_concentration
            )

            widget.concentrate_requested.connect(
                self.open_concentration_dialog
            )

            widget.went_down.connect(
                self._on_combatant_down
            )

            self.combatants_layout.addWidget(widget)

        if not self.combat.combatants:
            self.current_turn_label.setText("NO COMBATANTS")
        elif not self.combat.started:
            self.current_turn_label.setText("COMBAT NOT STARTED")
        else:
            self.current_turn_label.setText(
                f"CURRENT TURN: {self.combat.current_combatant.name}"
            )        

        self.start_combat_button.setEnabled(not self.combat.started and bool(self.combat.combatants))
        self.end_turn_button.setEnabled(self.combat.started)

    def end_turn(self) -> None:
        """
        Advances the combat to the next turn and refreshes the UI.
        """
        self.combat.next_turn()
        self.has_unsaved_changes = True
        self.refresh()

    def add_combatant(
        self,
        name: str,
        max_hp: int,
        current_hp: int,
        initiative: int,
        legendary_action_limit: int = 0,
    ) -> None:
        """
        Adds a combatant to the current combat and refreshes the UI.
        """
        combatant = Combatant(
            name=name,
            max_hp=max_hp,
            current_hp=current_hp,
            initiative=initiative,
            legendary_action_limit=legendary_action_limit,
        )

        self.combat.add_combatant(combatant)
        self.has_unsaved_changes = True
        self.refresh()

    def open_combatant_dialog(self) -> None:
        """
        Opens the dialog for creating a new combatant.
        """
        dialog = CombatantDialog()

        if dialog.exec():
            combatant = dialog.create_combatant()
            self.combat.add_combatant(combatant)
            self.has_unsaved_changes = True
            self.refresh()

    def remove_combatant(self, combatant: Combatant) -> None:
        """
        Removes a combatant from the current combat and refreshes the UI.
        """
        self.combat.remove_combatant(combatant)
        self.has_unsaved_changes = True
        self.refresh()

    def move_combatant(
        self,
        combatant: Combatant,
        new_index: int,
    ) -> None:
        """
        Moves a combatant to a new position and resfreshes the UI.
        """
        self.combat.move_combatant(
            combatant,
            new_index,
        )
        self.has_unsaved_changes = True
        self.refresh()

    def sort_by_initiative(self) -> None:
        """
        Sorts combatants by initiative and refreshes the UI.
        """
        self.combat.sort_by_initiative()
        self.has_unsaved_changes = True 
        self.refresh()

    def save_combat(self) -> None:
        """
        Saves the current combat through the combat repository.
        Asks for a name the first time an unnamed encounter is saved.
        """
        if self.combat_repository is None:
            raise RuntimeError(
                "Cannot save combat without a combat repository."
            )
        if self.combat.name == "Unnamed Encounter":
            name, ok = QInputDialog.getText(
                self,
                "Save Combat",
                "Enter a name for the combat encounter:"
            )

            if not ok:
                return

            clean_name = name.strip()

            if clean_name:
                self.combat.name = clean_name      

        self.combat_repository.save(self.combat)
        self.has_unsaved_changes = False

        self.status_label.setText(
            f"COMBAT SAVED: {self.combat.name}"
        )


    def open_combat(self) -> None:
        """
        Opens the dialog for selecting a saved combat encounter.
        """
        if self.has_unsaved_changes:
            self.unsaved_changes_dialog = UnsavedChangesDialog()

            self.unsaved_changes_dialog.accepted.connect(
                self._continue_open_combat
            )

            self.unsaved_changes_dialog.show()
            return

        self._show_open_combat_dialog()

    def _show_open_combat_dialog(self) -> None:
        """
        Creates, connects and shows the dialog for opening a saved combat.
        """
        self.open_combat_dialog = OpenCombatDialog(
            self.combat_repository
        )

        self.open_combat_dialog.accepted.connect(
            self._load_selected_combat
        )

        self.open_combat_dialog.combat_renamed.connect(
            self._on_combat_renamed
        )

        self.open_combat_dialog.show()

    def _load_selected_combat(self) -> None:
        """
        Loads the combat selected in the open combat dialog.
        """
        combat_id = self.open_combat_dialog.selected_combat_id

        if combat_id is None:
            return

        combat = self.combat_repository.get_by_id(combat_id)

        if combat is None:
            return

        self.combat = combat
        self.refresh()

        self.status_label.setText(
            f"COMBAT LOADED: {self.combat.name}"
        )

    def _on_combat_renamed(self, combat_id: str, name: str) -> None:
        """
        Updates the current combat's name if it was renamed elsewhere
        """
        if combat_id != self.combat.id:
            return

        self.combat.name = name

    def new_combat(self) -> None:
        """
        Opens the dialog for creating a new combat encounter.
        """
        if self.has_unsaved_changes:
            self.unsaved_changes_dialog = UnsavedChangesDialog()

            self.unsaved_changes_dialog.accepted.connect(
                self._continue_new_combat
            )

            self.unsaved_changes_dialog.show()
            return

        
        self.new_combat_dialog = NewCombatDialog()

        self.new_combat_dialog.accepted.connect(
            self._create_new_combat
        )

        self.new_combat_dialog.show()

    def _create_new_combat(self) -> None:
        """
        Creates a new combat using the name entered in the dialog.
        """
        name = self.new_combat_dialog.selected_name

        self.combat = Combat(name=name)
        self.refresh()

    def _continue_new_combat(self) -> None:
        """
        Continues creating a new combat after resolving unsaved changes.
        """
        if self.unsaved_changes_dialog.selected_action == "save":
            self.save_combat()

            if self.has_unsaved_changes:
                return


        self.has_unsaved_changes = False
        self.new_combat()

    def _continue_open_combat(self) -> None:
        """
        Continues opening a combat after resolving unsaved changes.
        """
        if self.unsaved_changes_dialog.selected_action == "save":
            self.save_combat()

            if self.has_unsaved_changes:
                return

        self.has_unsaved_changes = False

        self._show_open_combat_dialog()
        
    def _mark_unsaved_changes(self) -> None:
        """
        Marks the current combat as having unsaved changes.
        """
        self.has_unsaved_changes = True

    def closeEvent(self, event) -> None:
        """
        Asks what to do with unsaved changes before closing the window.
        """
        if self.has_unsaved_changes:
            dialog = UnsavedChangesDialog()

            if not dialog.exec():
                event.ignore()
                return

            if dialog.selected_action == "save":
                    self.save_combat()

                    if self.has_unsaved_changes:
                        event.ignore()
                        return

        event.accept()

    def start_combat(self) -> None:
        """
        Starts the combat and refreshes the UI.
        """
        self.combat.start()
        self.has_unsaved_changes = True
        self.refresh()

    def drop_concentration(self, combatant: Combatant) -> None:
        """
        Drops concentration for the given combatant and refreshes the UI.
        """
        self.combat.drop_concentration(combatant)
        self.has_unsaved_changes = True
        self.refresh()

    def open_concentration_dialog(self, caster: Combatant) -> None:
        """
        Opens the dialog for starting a concentration effect.
        If the caster is at their concentration limit, asks what to drop first.
        """
        dialog = ConcentrationDialog(self.combat.combatants)

        if not dialog.exec():
            return

        targets = dialog.selected_targets()
        template = dialog.create_template()

        try:
            self.combat.apply_concentration(caster, targets, template)
        except ValueError:
            if not self._ask_concentration_to_drop(caster):
                return

            self.combat.apply_concentration(caster, targets, template)

        self.has_unsaved_changes = True
        self.refresh()

    def _ask_concentration_to_drop(self, caster: Combatant) -> bool:
        """
        Asks which concentration to drop and drops it.
        Returns False if the user cancelled.
        """
        concentrations = self.combat.concentrations_of(caster)
        ids = list(concentrations.keys())
        names = list(concentrations.values())

        name, ok = QInputDialog.getItem(
            self,
            "CONCENTRATION LIMIT",
            f"{caster.name} is at their concentration limit. Drop which one?",
            names,
            0,
            False,
        )

        if not ok:
            return False

        self.combat.drop_concentration_by_id(ids[names.index(name)])
        return True
    
    def _on_combatant_down(self, combatant: Combatant) -> None:
        """
        Handles the event when a combatant goes down. If the combatant is concentrating on any effects, it prompts the user to drop concentration.
        """
        concentrating_on = self.combat.concentration_names_of(combatant)

        if not concentrating_on:
            return

        effects_list = ", ".join(concentrating_on)
        message = (
            f"{combatant.name} is down and concentrating on {effects_list}. "
            "Drop concentration?"
        )

        answer = QMessageBox.question(
            self,
            "DROP CONCENTRATION",
            message,
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        self.drop_concentration(combatant)

    def edit_combatant(self, combatant: Combatant) -> None:
        """
        Opens the dialog for editing an existing combatant.
        """
        dialog = CombatantDialog(combatant=combatant)

        if dialog.exec():
            dialog.apply_changes()
            self.has_unsaved_changes = True
            self.refresh()

    def save_to_library(self, combatant: Combatant) -> None:
        """
        Saves a combatant as a reusable template in the participant library.
        """
        bonus, ok = QInputDialog.getInt(
            self,
            "Save to library",
            f"Initiative bonus for {combatant.name}:",
            0,
            -10,
            20,
        )

        if not ok:
            return

        template = ParticipantTemplate.from_combatant(combatant, initiative_bonus=bonus)

        library = self.participant_storage.load()
        library.add(template)
        self.participant_storage.save(library)

        self.status_label.setText(f"SAVED TO LIBRARY: {combatant.name}")

    def open_library_dialog(self) -> None:
        """
        Opens the dialog for selecting a participant template from the library.
        """
        templates = self.participant_storage.load().list()

        dialog = LibraryDialog(templates, parent=self)

        if not dialog.exec():
            return

        self.combat.add_from_template(
            template=dialog.selected_template(),
            count=dialog.count_input.value(),
            initiative=dialog.initiative_input.value()
        )

        self.has_unsaved_changes = True
        self.refresh()
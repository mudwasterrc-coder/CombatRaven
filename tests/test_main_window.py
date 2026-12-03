from PySide6.QtCore import Qt
from PySide6.QtGui import QCloseEvent
from PySide6.QtWidgets import QMessageBox, QSpinBox

from combat_raven.models.combat import Combat
from combat_raven.ui.main_window import MainWindow
from combat_raven.models.combatant import Combatant, CombatantType
from combat_raven.ui.combatants_container import CombatantsContainer
from combat_raven.repositories.combat_repository import CombatRepository
from combat_raven.models.effect import Effect
from combat_raven.models.effect_template import EffectTemplate
from combat_raven.ui.unsaved_changes_dialog import UnsavedChangesDialog
from combat_raven.storage.participant_storage import ParticipantStorage
from combat_raven.models.participant_template import ParticipantTemplate
from combat_raven.repositories.participant_repository import ParticipantRepository


def test_main_window_can_start_with_no_combatants(qtbot):
    combat = Combat()
    window = MainWindow(combat)
    qtbot.addWidget(window)

    assert len(combat.combatants) == 0

def test_main_window_can_add_a_combatant(qtbot):
    combat = Combat()
    window = MainWindow(combat)
    qtbot.addWidget(window)

    window.add_combatant(
        name="Strahd",
        max_hp=350,
        current_hp=350,
        initiative=22,
        legendary_action_limit=3,
    )

    assert len(combat.combatants) == 1
    assert combat.combatants[0].name == "Strahd"
    assert combat.combatants[0].max_hp == 350
    assert combat.combatants[0].current_hp == 350
    assert combat.combatants[0].initiative == 22
    assert combat.combatants[0].legendary_action_limit == 3

def test_main_window_has_add_combatant_button(qtbot):
    combat = Combat()
    window = MainWindow(combat)
    qtbot.addWidget(window)

    assert window.add_combatant_button.text() == "ADD COMBATANT"

def test_main_window_opens_combatant_dialog(qtbot, monkeypatch):
    combat = Combat()
    window = MainWindow(combat)
    qtbot.addWidget(window)

    opened = False

    class FakeDialog:
        def __init__(self):
            nonlocal opened
            opened = True

        def exec(self):
            return 0

    monkeypatch.setattr(
        "combat_raven.ui.main_window.CombatantDialog",
        FakeDialog,
    )

    window.add_combatant_button.click()

    assert opened is True

def test_main_window_adds_combatant_created_by_dialog(
    qtbot,
    monkeypatch,
):
    combat = Combat()
    window = MainWindow(combat)
    qtbot.addWidget(window)

    class FakeDialog:
        def exec(self):
            return 1

        def create_combatant(self):
            return Combatant(
                name="Strahd",
                max_hp=350,
                current_hp=350,
                initiative=22,
                legendary_action_limit=3,
            )

    monkeypatch.setattr(
        "combat_raven.ui.main_window.CombatantDialog",
        FakeDialog,
    )

    window.open_combatant_dialog()

    assert len(combat.combatants) == 1

    strahd = combat.combatants[0]

    assert strahd.name == "Strahd"
    assert strahd.max_hp == 350
    assert strahd.current_hp == 350
    assert strahd.initiative == 22
    assert strahd.legendary_action_limit == 3

def test_main_window_does_not_add_combatant_when_dialog_is_cancelled(
    qtbot,
    monkeypatch,
):
    combat = Combat()
    window = MainWindow(combat)
    qtbot.addWidget(window)

    class FakeDialog:
        def exec(self):
            return 0

        def create_combatant(self):
            raise AssertionError(
                "create_combatant should not be called"
            )

    monkeypatch.setattr(
        "combat_raven.ui.main_window.CombatantDialog",
        FakeDialog,
    )

    window.open_combatant_dialog()

    assert combat.combatants == []

def test_main_window_can_remove_a_combatant(qtbot):
    combat = Combat()

    fighter = Combatant(
        name="Fighter",
        initiative=15,
        current_hp=30,
        max_hp=30,
    )

    combat.add_combatant(fighter)

    window = MainWindow(combat)
    qtbot.addWidget(window)

    widget = window.combatants_layout.itemAt(0).widget()

    widget.remove_action.trigger()

    assert combat.combatants == []

def test_main_window_has_scrollable_combatants_list(qtbot):
    combat = Combat()
    window = MainWindow(combat)
    qtbot.addWidget(window)

    assert window.combatants_scroll_area is not None

def test_main_window_displays_many_combatants(qtbot):
    combat = Combat()

    for index in range(15):
        combat.add_combatant(
            Combatant(
                name=f"Combatant {index}",
                max_hp=100,
                current_hp=100,
                initiative=20 - index,
            )
        )

    window = MainWindow(combat)
    qtbot.addWidget(window)

    assert window.combatants_layout.count() == 15

def test_main_window_scroll_area_resizes_content(qtbot):
    combat = Combat()
    window = MainWindow(combat)
    qtbot.addWidget(window)

    assert window.combatants_scroll_area.widget() is (
        window.combatants_container
    )

    assert window.combatants_scroll_area.widgetResizable() is True

def  test_main_window_moves_combatant_when_move_is_requested(qtbot):
    combat = Combat()

    fighter = Combatant(
        name="Fighter",
        initiative=20,
        max_hp=30,
        current_hp=30,
    )

    wizard = Combatant(
        name="Wizard",
        initiative=15,
        max_hp=20,
        current_hp=20,
    )

    combat.add_combatant(fighter)
    combat.add_combatant(wizard)

    window = MainWindow(combat)
    qtbot.addWidget(window)

    widget = window.combatants_layout.itemAt(0).widget()

    widget.request_move(1)

    assert combat.combatants == [
        wizard,
        fighter,
    ]

def test_main_window_has_sort_by_initiative_button(qtbot):
    combat = Combat()
    window = MainWindow(combat)
    qtbot.addWidget(window)

    assert (
        window.sort_by_initiative_button.text() == "SORT BY INITIATIVE"
    )

def test_main_window_sorts_combatants_by_initiative(qtbot):
    combat = Combat()

    goblin = Combatant(
        name="Goblin",
        max_hp=7,
        current_hp=7,
        initiative=10,
    )

    fighter = Combatant(
        name="Fighter",
        max_hp=30,
        current_hp=30,
        initiative=20,
    )

    wizard = Combatant(
        name="Wizard",
        max_hp=20,
        current_hp=20,
        initiative=15,
    )

    combat.add_combatant(goblin)
    combat.add_combatant(fighter)
    combat.add_combatant(wizard)

    window = MainWindow(combat)
    qtbot.addWidget(window)

    window.sort_by_initiative_button.click()

    assert combat.combatants == [
        fighter,
        wizard,
        goblin,
    ]

def test_main_window_uses_combatants_container(qtbot):
    combat = Combat()

    window = MainWindow(combat)
    qtbot.addWidget(window)

    assert isinstance(
        window.combatants_container,
        CombatantsContainer,
    )

def test_main_window_moves_combatant_when_drop_is_requested(qtbot):
    combat = Combat()

    fighter = Combatant(
        name="Fighter",
        initiative=20,
        max_hp=30,
        current_hp=30,
    )

    wizard = Combatant(
        name="Wizard",
        initiative=15,
        max_hp=20,
        current_hp=20,
    )

    combat.add_combatant(fighter)
    combat.add_combatant(wizard)

    window = MainWindow(combat)
    qtbot.addWidget(window)

    window.combatants_container.drop_requested.emit(
        wizard,
        0,
    )

    assert combat.combatants == [
        wizard,
        fighter,
    ]

def test_main_window_reorders_widgets_when_combatant_is_moved(qtbot):
    combat = Combat()

    fighter = Combatant(
        name="Fighter",
        initiative=20,
        max_hp=30,
        current_hp=30,
    )

    wizard = Combatant(
        name="Wizard",
        initiative=15,
        max_hp=20,
        current_hp=20,
    )

    combat.add_combatant(fighter)
    combat.add_combatant(wizard)

    window = MainWindow(combat)
    qtbot.addWidget(window)

    window.combatants_container.drop_requested.emit(
        wizard,
        0,
    )

    first_widget = (
        window.combatants_container.layout()
        .itemAt(0)
        .widget()
    )

    second_widget = (
        window.combatants_container.layout()
        .itemAt(1)
        .widget()
    )

    assert first_widget.combatant is wizard
    assert second_widget.combatant is fighter

def test_main_window_has_combat_repository(qtbot, tmp_path):
    combat = Combat()
    repository = CombatRepository(tmp_path)

    window = MainWindow(combat, repository)
    qtbot.addWidget(window)

    assert window.combat_repository is repository

def test_main_window_can_save_current_combat(
    qtbot,
    tmp_path,
):
    combat = Combat(
        name="Assault on the Tower",
    )

    repository = CombatRepository(tmp_path)

    window = MainWindow(
        combat,
        repository,
    )
    qtbot.addWidget(window)

    window.save_combat()

    loaded = repository.get_by_id(combat.id)

    assert loaded is not None
    assert loaded.id == combat.id
    assert loaded.name == "Assault on the Tower"

def test_main_window_can_update_saved_combat(qtbot, tmp_path):
    combat = Combat(
        name="Assault on the Tower",
    )

    repository = CombatRepository(tmp_path)

    window = MainWindow(
        combat,
        repository,
    )
    qtbot.addWidget(window)

    window.save_combat()

    combat.name = "Assault on the Tower - Final Battle"

    window.save_combat()

    loaded = repository.get_by_id(combat.id)

    assert loaded is not None
    assert loaded.name == "Assault on the Tower - Final Battle"

def test_main_window_has_save_combat_button(qtbot, tmp_path):
    combat = Combat()
    repository = CombatRepository(tmp_path)

    window = MainWindow(combat, repository)
    qtbot.addWidget(window)

    assert window.save_combat_button is not None
    assert window.save_combat_button.text() == "SAVE COMBAT"

def test_main_window_save_combat_button_saves_combat(
    qtbot,
    tmp_path,
):
    combat = Combat(name="Assault on the Tower")
    repository = CombatRepository(tmp_path)

    window = MainWindow(combat, repository)
    qtbot.addWidget(window)

    qtbot.mouseClick(
        window.save_combat_button,
        Qt.MouseButton.LeftButton,
    )

    loaded = repository.get_by_id(combat.id)

    assert loaded is not None
    assert loaded.name == "Assault on the Tower"

def test_main_window_has_open_combat_button(qtbot, tmp_path):
    combat = Combat()
    repository = CombatRepository(tmp_path)

    window = MainWindow(combat, repository)
    qtbot.addWidget(window)

    assert window.open_combat_button is not None
    assert window.open_combat_button.text() == "OPEN ENCOUNTER"

def test_main_window_can_open_combat_dialog(qtbot, tmp_path):
    combat = Combat()
    repository = CombatRepository(tmp_path)

    window = MainWindow(combat, repository)
    qtbot.addWidget(window)

    window.open_combat()

    assert window.open_combat_dialog is not None

def test_main_window_can_load_selected_combat(
    qtbot,
    tmp_path,
):
    repository = CombatRepository(tmp_path)

    saved_combat = Combat(
        name="Assault on the Tower",
    )
    repository.save(saved_combat)

    current_combat = Combat(
        name="Current Encounter",
    )

    window = MainWindow(
        current_combat,
        repository,
    )
    qtbot.addWidget(window)

    window.open_combat()

    window.open_combat_dialog.combat_list.setCurrentRow(0)
    window.open_combat_dialog.open_button.click()

    assert window.combat.id == saved_combat.id
    assert window.combat.name == "Assault on the Tower"

def test_main_window_refreshes_after_loading_combat(
    qtbot,
    tmp_path,
):
    repository = CombatRepository(tmp_path)

    saved_combat = Combat(name="Saved Encounter")

    fighter = Combatant(
        name="Fighter",
        initiative=20,
        max_hp=30,
        current_hp=17,
    )

    saved_combat.add_combatant(fighter)
    repository.save(saved_combat)

    current_combat = Combat(name="Current Encounter")

    window = MainWindow(
        current_combat,
        repository,
    )
    qtbot.addWidget(window)

    window.open_combat()

    window.open_combat_dialog.combat_list.setCurrentRow(0)
    window.open_combat_dialog.open_button.click()

    assert window.round_label.text() == "ROUND 0"
    assert window.current_turn_label.text() == "COMBAT NOT STARTED"
    assert (
        window.combatants_layout.itemAt(0).widget().combatant
        is window.combat.combatants[0]
    )

def test_main_window_restores_saved_combat_state(
        qtbot,
        tmp_path,
):
    repository = CombatRepository(tmp_path)

    saved_combat = Combat(name="Boss Fight")

    fighter = Combatant(
        name="Fighter",
        initiative=20,
        max_hp=30,
        current_hp=17,
    )

    wizard = Combatant(
        name="Wizard",
        initiative=15,
        max_hp=20,
        current_hp=8,
    )

    saved_combat.add_combatant(fighter)
    saved_combat.add_combatant(wizard)

    saved_combat.start()
    saved_combat.next_turn()

    repository.save(saved_combat)

    current_combat = Combat(name="Empty Encounter")

    window = MainWindow(
        current_combat,
        repository,
    )
    qtbot.addWidget(window)

    window.open_combat()

    window.open_combat_dialog.combat_list.setCurrentRow(0)
    window.open_combat_dialog.open_button.click()

    assert window.combat.id == saved_combat.id
    assert window.combat.name == "Boss Fight"
    assert window.combat.current_round == 1
    assert window.combat.current_turn_index == 1
    assert window.combat.current_combatant.name == "Wizard"
    assert window.combat.combatants[0].current_hp == 17
    assert window.combat.combatants[1].current_hp == 8

def test_main_window_restores_saved_combat_effects(
    qtbot,
    tmp_path,
):
    repository = CombatRepository(tmp_path)

    saved_combat = Combat(name="Blessed Battle")

    fighter = Combatant(
        name="Fighter",
        initiative=20,
        max_hp=30,
        current_hp=17,
    )

    bless = EffectTemplate(
        name="Bless",
        default_duration=10,
        concentration=True,
        notes="+1d4 to attack rolls and saving throws",
    )

    effect = Effect.from_template(bless)
    effect.tick()
    effect.tick()

    fighter.effects.append(effect)
    saved_combat.add_combatant(fighter)

    repository.save(saved_combat)

    current_combat = Combat(name="Empty Encounter")

    window = MainWindow(
        current_combat,
        repository,
    )
    qtbot.addWidget(window)

    window.open_combat()

    window.open_combat_dialog.combat_list.setCurrentRow(0)
    window.open_combat_dialog.open_button.click()

    loaded_effect = window.combat.combatants[0].effects[0]

    assert loaded_effect.template.name == "Bless"
    assert loaded_effect.remaining_rounds == 8
    assert loaded_effect.concentration is True
    assert loaded_effect.enabled is True
    assert loaded_effect.notes == "+1d4 to attack rolls and saving throws"

def test_main_window_can_create_new_combat(qtbot, tmp_path):
    current_combat = Combat(
        name="Current Encounter",
    )

    repository = CombatRepository(tmp_path)

    window = MainWindow(
        current_combat,
        repository,
    )
    qtbot.addWidget(window)

    window.new_combat()

    window.new_combat_dialog.name_input.setText(
        "New Encounter"
    )

    window.new_combat_dialog.create_button.click()

    assert window.combat is not current_combat
    assert window.combat.name == "New Encounter"
    assert window.combat.combatants == []

def test_main_window_can_create_named_combat(
    qtbot,
    tmp_path,
):
    repository = CombatRepository(tmp_path)

    current_combat = Combat(
        name="Current Encounter",
    )

    window = MainWindow(
        current_combat,
        repository,
    )
    qtbot.addWidget(window)

    window.new_combat()

    window.new_combat_dialog.name_input.setText(
        "Assault on the Tower"
    )

    window.new_combat_dialog.create_button.click()

    assert window.combat.name == "Assault on the Tower"
    assert window.combat.combatants == []

def test_main_window_cancel_new_combat_keeps_current_combat(
    qtbot,
    tmp_path,
):
    repository = CombatRepository(tmp_path)

    current_combat = Combat(
        name="Current Encounter",
    )

    window = MainWindow(
        current_combat,
        repository,
    )
    qtbot.addWidget(window)

    window.new_combat()

    window.new_combat_dialog.name_input.setText(
        "Assault on the Tower"
    )

    window.new_combat_dialog.cancel_button.click()

    assert window.combat is current_combat
    assert window.combat.name == "Current Encounter"

def test_main_window_has_new_combat_button(qtbot, tmp_path):
    combat = Combat()
    repository = CombatRepository(tmp_path)

    window = MainWindow(combat, repository)
    qtbot.addWidget(window)

    assert window.new_combat_button is not None
    assert window.new_combat_button.text() == "NEW ENCOUNTER"

def test_main_window_new_combat_button_opens_dialog(
    qtbot,
    tmp_path,
):
    combat = Combat()
    repository = CombatRepository(tmp_path)

    window = MainWindow(combat, repository)
    qtbot.addWidget(window)

    qtbot.mouseClick(
        window.new_combat_button,
        Qt.MouseButton.LeftButton,
    )

    assert window.new_combat_dialog is not None
    assert window.new_combat_dialog.isVisible()

def test_main_window_can_create_named_combat_from_button(
    qtbot,
    tmp_path,
):
    repository = CombatRepository(tmp_path)

    current_combat = Combat(
        name="Current Encounter",
    )

    window = MainWindow(
        current_combat,
        repository,
    )
    qtbot.addWidget(window)

    qtbot.mouseClick(
        window.new_combat_button,
        Qt.MouseButton.LeftButton,
    )

    window.new_combat_dialog.name_input.setText(
        "Assault on the Tower"
    )

    qtbot.mouseClick(
        window.new_combat_dialog.create_button,
        Qt.MouseButton.LeftButton,
    )

    assert window.combat is not current_combat
    assert window.combat.name == "Assault on the Tower"
    assert window.combat.combatants == []

def test_main_window_has_status_label(qtbot, tmp_path):
    combat = Combat(name="Assault on the Tower")
    repository = CombatRepository(tmp_path)

    window = MainWindow(combat, repository)
    qtbot.addWidget(window)

    assert window.status_label is not None

def test_main_window_save_combat_shows_status(
    qtbot,
    tmp_path,
):
    combat = Combat(name="Assault on the Tower")
    repository = CombatRepository(tmp_path)

    window = MainWindow(combat, repository)
    qtbot.addWidget(window)

    window.save_combat()

    assert window.status_label.text() == (
        "COMBAT SAVED: Assault on the Tower"
    )

def test_main_window_open_combat_shows_status(
    qtbot,
    tmp_path,
):
    repository = CombatRepository(tmp_path)

    saved_combat = Combat(name="Assault on the Tower")
    repository.save(saved_combat)

    current_combat = Combat(name="Current Encounter")

    window = MainWindow(current_combat, repository)
    qtbot.addWidget(window)

    window.open_combat()

    window.open_combat_dialog.combat_list.setCurrentRow(0)
    window.open_combat_dialog.open_button.click()

    assert window.status_label.text() == (
        "COMBAT LOADED: Assault on the Tower"
    )

def test_main_window_save_button_saves_combat(
    qtbot,
    tmp_path,
):
    combat = Combat(name="Assault on the Tower")
    repository = CombatRepository(tmp_path)

    window = MainWindow(combat, repository)
    qtbot.addWidget(window)

    qtbot.mouseClick(
        window.save_combat_button,
        Qt.MouseButton.LeftButton,
    )

    loaded = repository.get_by_id(combat.id)

    assert loaded is not None
    assert loaded.name == "Assault on the Tower"
    assert window.status_label.text() == (
        "COMBAT SAVED: Assault on the Tower"
    )

def test_main_window_open_button_opens_dialog(
    qtbot,
    tmp_path,
):
    repository = CombatRepository(tmp_path)

    combat = Combat(name="Assault on the Tower")
    repository.save(combat)

    current_combat = Combat(name="Current Encounter")

    window = MainWindow(current_combat, repository)
    qtbot.addWidget(window)

    qtbot.mouseClick(
        window.open_combat_button,
        Qt.MouseButton.LeftButton,
    )

    assert window.open_combat_dialog is not None
    assert window.open_combat_dialog.isVisible()

def test_main_window_open_button_loads_selected_combat(
    qtbot,
    tmp_path,
):
    repository = CombatRepository(tmp_path)

    saved_combat = Combat(
        name="Assault on the Tower",
    )
    repository.save(saved_combat)

    current_combat = Combat(
        name="Current Encounter",
    )

    window = MainWindow(
        current_combat,
        repository,
    )
    qtbot.addWidget(window)

    qtbot.mouseClick(
        window.open_combat_button,
        Qt.MouseButton.LeftButton,
    )

    window.open_combat_dialog.combat_list.setCurrentRow(0)

    qtbot.mouseClick(
        window.open_combat_dialog.open_button,
        Qt.MouseButton.LeftButton,
    )

    assert window.combat.id == saved_combat.id
    assert window.combat.name == "Assault on the Tower"
    assert window.status_label.text() == (
        "COMBAT LOADED: Assault on the Tower"
    )

def test_main_window_open_button_opens_dialog_after_delete(
    qtbot,
    tmp_path,
):
    repository = CombatRepository(tmp_path)

    combat = Combat(name="Assault on the Tower")
    repository.save(combat)

    window = MainWindow(
        Combat(name="Current Encounter"),
        repository,
    )
    qtbot.addWidget(window)

    qtbot.mouseClick(
        window.open_combat_button,
        Qt.MouseButton.LeftButton,
    )

    assert hasattr(window, "open_combat_dialog")
    assert window.open_combat_dialog.isVisible()

def test_main_window_starts_without_unsaved_changes(
    qtbot,
    tmp_path,
):
    combat = Combat(name="Assault on the Tower")
    repository = CombatRepository(tmp_path)

    window = MainWindow(combat, repository)
    qtbot.addWidget(window)

    assert window.has_unsaved_changes is False

def test_main_window_marks_changes_after_adding_combatant(
    qtbot,
    tmp_path,
):
    combat = Combat(name="Assault on the Tower")
    repository = CombatRepository(tmp_path)

    window = MainWindow(combat, repository)
    qtbot.addWidget(window)

    window.add_combatant(
        name="Goblin",
        max_hp=7,
        current_hp=7,
        initiative=15,
    )

    assert window.has_unsaved_changes is True

def test_main_window_marks_changes_after_removing_combatant(
    qtbot,
    tmp_path,
):
    combat = Combat(name="Assault on the Tower")
    repository = CombatRepository(tmp_path)

    window = MainWindow(combat, repository)
    qtbot.addWidget(window)

    window.add_combatant(
        name="Goblin",
        max_hp=7,
        current_hp=7,
        initiative=15,
    )

    window.has_unsaved_changes = False

    combatant = combat.combatants[0]
    window.remove_combatant(combatant)

    assert window.has_unsaved_changes is True

def test_main_window_marks_changes_after_moving_combatant(
    qtbot,
    tmp_path,
):
    combat = Combat(name="Assault on the Tower")
    repository = CombatRepository(tmp_path)

    window = MainWindow(combat, repository)
    qtbot.addWidget(window)

    window.add_combatant(
        name="Goblin",
        max_hp=7,
        current_hp=7,
        initiative=15,
    )

    window.add_combatant(
        name="Orc",
        max_hp=15,
        current_hp=15,
        initiative=10,
    )

    window.has_unsaved_changes = False

    combatant = combat.combatants[0]
    window.move_combatant(combatant, 1)

    assert window.has_unsaved_changes is True

def test_main_window_marks_changes_after_sorting_combatants(
    qtbot,
    tmp_path,
):
    combat = Combat(name="Assault on the Tower")
    repository = CombatRepository(tmp_path)

    window = MainWindow(combat, repository)
    qtbot.addWidget(window)

    window.add_combatant(
        name="Goblin",
        max_hp=7,
        current_hp=7,
        initiative=10,
    )

    window.add_combatant(
        name="Orc",
        max_hp=15,
        current_hp=15,
        initiative=20,
    )

    window.has_unsaved_changes = False

    window.sort_by_initiative()

    assert window.has_unsaved_changes is True

def test_main_window_save_clears_unsaved_changes(
    qtbot,
    tmp_path,
):
    combat = Combat(name="Assault on the Tower")
    repository = CombatRepository(tmp_path)

    window = MainWindow(combat, repository)
    qtbot.addWidget(window)

    window.add_combatant(
        name="Goblin",
        max_hp=7,
        current_hp=7,
        initiative=15,
    )

    assert window.has_unsaved_changes is True

    window.save_combat()

    assert window.has_unsaved_changes is False

def test_unsaved_changes_dialog_has_save_button(qtbot):
    dialog = UnsavedChangesDialog()
    qtbot.addWidget(dialog)

    assert dialog.save_button is not None

def test_unsaved_changes_dialog_has_discard_button(qtbot):
    dialog = UnsavedChangesDialog()
    qtbot.addWidget(dialog)

    assert dialog.discard_button is not None

def test_unsaved_changes_dialog_has_cancel_button(qtbot):
    dialog = UnsavedChangesDialog()
    qtbot.addWidget(dialog)

    assert dialog.cancel_button is not None

def test_unsaved_changes_dialog_has_title(qtbot):
    dialog = UnsavedChangesDialog()
    qtbot.addWidget(dialog)

    assert dialog.windowTitle() == "UNSAVED CHANGES"

def test_unsaved_changes_dialog_has_main_layout(qtbot):
    dialog = UnsavedChangesDialog()
    qtbot.addWidget(dialog)

    assert dialog.layout() is not None

def test_unsaved_changes_dialog_has_button_layout(qtbot):
    dialog = UnsavedChangesDialog()
    qtbot.addWidget(dialog)

    assert dialog.button_layout is not None

def test_unsaved_changes_dialog_cancel_rejects(qtbot):
    dialog = UnsavedChangesDialog()
    qtbot.addWidget(dialog)

    dialog.cancel_button.click()

    assert dialog.result() == 0

def test_unsaved_changes_dialog_discard_accepts(qtbot):
    dialog = UnsavedChangesDialog()
    qtbot.addWidget(dialog)

    dialog.discard_button.click()

    assert dialog.result() == 1

def test_unsaved_changes_dialog_save_sets_selected_action(qtbot):
    dialog = UnsavedChangesDialog()
    qtbot.addWidget(dialog)

    dialog.save_button.click()

    assert dialog.selected_action == "save"

def test_main_window_new_combat_shows_unsaved_changes_dialog(
     qtbot,
      tmp_path,
    ):
    repository= CombatRepository(tmp_path)

    combat = Combat(name="Current Encounter")

    window = MainWindow(
        combat,
         repository,
     )
    qtbot.addWidget(window)

    window.has_unsaved_changes = True

    window.new_combat()

    assert window.unsaved_changes_dialog is not None

def test_main_window_new_combat_cancel_keeps_current_combat(
        qtbot,
        tmp_path,
    ):
        repository = CombatRepository(tmp_path)

        combat = Combat(name="Current Encounter")

        window = MainWindow( combat, repository)

        qtbot.addWidget(window)

        window.has_unsaved_changes = True

        window.new_combat()

        window.unsaved_changes_dialog.cancel_button.click()

        assert window.combat.name == "Current Encounter"
        assert window.has_unsaved_changes is True

def test_main_window_new_combat_discard_opens_new_combat_dialog(
    qtbot,
    tmp_path,
):
    repository = CombatRepository(tmp_path)

    combat = Combat(name="Current Encounter")

    window = MainWindow(
        combat,
        repository,
    )
    qtbot.addWidget(window)

    window.has_unsaved_changes = True

    window.new_combat()

    window.unsaved_changes_dialog.discard_button.click()

    assert window.new_combat_dialog is not None

def test_main_window_new_combat_save_opens_new_combat_dialog(
    qtbot,
    tmp_path,
):
    repository = CombatRepository(tmp_path)

    combat = Combat(name="Current Encounter")

    window = MainWindow(
        combat,
        repository,
    )
    qtbot.addWidget(window)

    window.has_unsaved_changes = True

    window.new_combat()

    window.unsaved_changes_dialog.save_button.click()

    assert window.has_unsaved_changes is False
    assert window.new_combat_dialog is not None

def test_main_window_new_combat_save_persists_current_combat(
    qtbot,
    tmp_path,
):
    repository = CombatRepository(tmp_path)

    combat = Combat(name="Current Encounter")

    window = MainWindow(
        combat,
        repository,
    )
    qtbot.addWidget(window)

    window.add_combatant(
        name="Goblin",
        max_hp=7,
        current_hp=7,
        initiative=15,
    )

    window.new_combat()

    window.unsaved_changes_dialog.save_button.click()

    saved = repository.get_by_id(combat.id)

    assert saved is not None
    assert saved.name == "Current Encounter"
    assert len(saved.combatants) == 1
    assert saved.combatants[0].name == "Goblin"

def test_main_window_open_combat_shows_unsaved_changes_dialog(
    qtbot,
    tmp_path,
):
    repository = CombatRepository(tmp_path)

    combat = Combat(name="Current Encounter")

    window = MainWindow(
        combat,
        repository,
    )
    qtbot.addWidget(window)

    window.has_unsaved_changes = True

    window.open_combat()

    assert window.unsaved_changes_dialog is not None

def test_main_window_open_combat_discard_opens_open_combat_dialog(
    qtbot,
    tmp_path,
):
    repository = CombatRepository(tmp_path)

    saved_combat = Combat(name="Saved Encounter")
    repository.save(saved_combat)

    current_combat = Combat(name="Current Encounter")

    window = MainWindow(
        current_combat,
        repository,
    )
    qtbot.addWidget(window)

    window.has_unsaved_changes = True

    window.open_combat()

    window.unsaved_changes_dialog.discard_button.click()

    assert window.open_combat_dialog is not None

def test_main_window_open_combat_save_opens_open_combat_dialog(
    qtbot,
    tmp_path,
):
    repository = CombatRepository(tmp_path)

    saved_combat = Combat(name="Saved Encounter")
    repository.save(saved_combat)

    current_combat = Combat(name="Current Encounter")

    window = MainWindow(
        current_combat,
        repository,
    )
    qtbot.addWidget(window)

    window.has_unsaved_changes = True

    window.open_combat()

    window.unsaved_changes_dialog.save_button.click()

    assert window.has_unsaved_changes is False
    assert window.open_combat_dialog is not None

def test_main_window_open_combat_after_save_can_load_selected_combat(
    qtbot,
    tmp_path,
):
    repository = CombatRepository(tmp_path)

    saved_combat = Combat(name="Saved Encounter")
    repository.save(saved_combat)

    current_combat = Combat(name="Current Encounter")

    window = MainWindow(
        current_combat,
        repository,
    )
    qtbot.addWidget(window)

    window.has_unsaved_changes = True

    window.open_combat()

    window.unsaved_changes_dialog.save_button.click()

    for row in range(
        window.open_combat_dialog.combat_list.count()
    ):
        item = window.open_combat_dialog.combat_list.item(row)

        if item.text() == "Saved Encounter":
            window.open_combat_dialog.combat_list.setCurrentRow(row)
            break    

    window.open_combat_dialog.open_button.click()

    assert window.combat.name == "Saved Encounter"
    assert window.has_unsaved_changes is False

def test_main_window_open_combat_cancel_keeps_current_combat(
    qtbot,
    tmp_path,
):
    repository = CombatRepository(tmp_path)

    saved_combat = Combat(name="Saved Encounter")
    repository.save(saved_combat)

    current_combat = Combat(name="Current Encounter")

    window = MainWindow(
        current_combat,
        repository,
    )
    qtbot.addWidget(window)

    window.has_unsaved_changes = True

    window.open_combat()

    window.unsaved_changes_dialog.cancel_button.click()

    assert window.combat.name == "Current Encounter"
    assert window.has_unsaved_changes is True
    assert not hasattr(window, "open_combat_dialog")

def test_adding_combatant_from_dialog_marks_unsaved_changes(
    qtbot,
    monkeypatch,
):
    combat = Combat()
    window = MainWindow(combat)
    qtbot.addWidget(window)

    class FakeDialog:
        def exec(self):
            return 1

        def create_combatant(self):
            return Combatant(
                name="Goblin",
                initiative=12,
                current_hp=7,
                max_hp=7,
            )

    monkeypatch.setattr(
        "combat_raven.ui.main_window.CombatantDialog",
        FakeDialog,
    )

    window.add_combatant_button.click()

    assert window.has_unsaved_changes is True

def test_end_turn_marks_unsaved_changes(qtbot):
    combat = Combat()
    combat.add_combatant(
        Combatant(name="Fighter", initiative=20, current_hp=30, max_hp=30)
    )
    combat.add_combatant(
        Combatant(name="Wizard", initiative=10, current_hp=18, max_hp=18)
    )
    combat.start()

    window = MainWindow(combat)
    qtbot.addWidget(window)

    window.end_turn_button.click()

    assert window.has_unsaved_changes is True

def test_using_reaction_in_widget_marks_unsaved_changes(qtbot):
    combat = Combat()
    combat.add_combatant(
        Combatant(name="Fighter", initiative=15, current_hp=30, max_hp=30)
    )
    combat.start()

    window = MainWindow(combat)
    qtbot.addWidget(window)

    widget = window.combatants_layout.itemAt(0).widget()
    widget.use_reaction_button.click()

    assert window.has_unsaved_changes is True

def test_closing_with_unsaved_changes_can_be_cancelled(qtbot, monkeypatch):
    window = MainWindow(Combat())
    qtbot.addWidget(window)
    window.has_unsaved_changes = True

    class FakeDialog:
        selected_action = None

        def exec(self):
            return 0

    monkeypatch.setattr(
        "combat_raven.ui.main_window.UnsavedChangesDialog",
        FakeDialog,
    )

    event = QCloseEvent()
    window.closeEvent(event)

    assert event.isAccepted() is False

def test_closing_with_save_saves_the_combat(qtbot, monkeypatch, tmp_path):
    repository = CombatRepository(tmp_path)
    combat = Combat(name="Cripta de Strahd")
    window = MainWindow(combat, repository)
    qtbot.addWidget(window)
    window.has_unsaved_changes = True

    class FakeDialog:
        selected_action = "save"

        def exec(self):
            return 1

    monkeypatch.setattr(
        "combat_raven.ui.main_window.UnsavedChangesDialog",
        FakeDialog,
    )

    event = QCloseEvent()
    window.closeEvent(event)

    assert repository.get_by_id(combat.id) is not None
    assert event.isAccepted() is True

def test_renaming_current_combat_updates_window_combat_name(qtbot, tmp_path):
    repository = CombatRepository(tmp_path)
    combat = Combat(name="Cripta")
    repository.save(combat)

    window = MainWindow(combat, repository)
    qtbot.addWidget(window)

    window.open_combat()
    window.open_combat_dialog.combat_renamed.emit(combat.id, "Cripta de Strahd")

    assert window.combat.name == "Cripta de Strahd"

def test_start_button_starts_the_combat(qtbot):
    combat = Combat()
    combat.add_combatant(
        Combatant(name="Wizard", initiative=10, current_hp=18, max_hp=18)
    )
    combat.add_combatant(
        Combatant(name="Fighter", initiative=20, current_hp=30, max_hp=30)
    )

    window = MainWindow(combat)
    qtbot.addWidget(window)

    window.start_combat_button.click()

    assert combat.started is True
    assert combat.current_round == 1
    assert combat.current_combatant.name == "Fighter"
    assert window.has_unsaved_changes is True

def test_start_button_is_disabled_after_starting(qtbot):
    combat = Combat()
    combat.add_combatant(
        Combatant(name="Fighter", initiative=20, current_hp=30, max_hp=30)
    )

    window = MainWindow(combat)
    qtbot.addWidget(window)

    assert window.start_combat_button.isEnabled() is True

    window.start_combat_button.click()

    assert window.start_combat_button.isEnabled() is False

def test_end_turn_is_disabled_until_combat_starts(qtbot):
    combat = Combat()
    combat.add_combatant(
        Combatant(name="Fighter", initiative=20, current_hp=30, max_hp=30)
    )

    window = MainWindow(combat)
    qtbot.addWidget(window)

    assert window.end_turn_button.isEnabled() is False

    window.start_combat_button.click()

    assert window.end_turn_button.isEnabled() is True

def test_start_button_is_disabled_without_combatants(qtbot):
    combat = Combat()
    window = MainWindow(combat)
    qtbot.addWidget(window)

    assert window.start_combat_button.isEnabled() is False

    window.add_combatant(name="Goblin", max_hp=7, current_hp=7, initiative=12)

    assert window.start_combat_button.isEnabled() is True

def test_main_window_shows_caster_concentration_on_card(qtbot):
    combat = Combat()
    cleric = Combatant(name="Cleric", initiative=10, current_hp=25, max_hp=25)
    fighter = Combatant(name="Fighter", initiative=20, current_hp=30, max_hp=30)
    combat.add_combatant(cleric)
    combat.add_combatant(fighter)
    bless = EffectTemplate(name="Bless", default_duration=10, concentration=True)
    combat.apply_concentration(cleric, [fighter], bless)

    window = MainWindow(combat)
    qtbot.addWidget(window)

    cleric_card = window.combatants_layout.itemAt(0).widget()

    assert cleric_card.concentration_label.text() == "Concentrating: Bless"

def test_main_window_shows_effect_source_on_target_card(qtbot):
    combat = Combat()
    cleric = Combatant(name="Cleric", initiative=10, current_hp=25, max_hp=25)
    fighter = Combatant(name="Fighter", initiative=20, current_hp=30, max_hp=30)
    combat.add_combatant(cleric)
    combat.add_combatant(fighter)
    bless = EffectTemplate(name="Bless", default_duration=10, concentration=True)
    combat.apply_concentration(cleric, [fighter], bless)

    window = MainWindow(combat)
    qtbot.addWidget(window)

    fighter_card = window.combatants_layout.itemAt(1).widget()

    assert fighter_card.effects_label.text() == "Bless (10) from Cleric"

def test_drop_concentration_from_card_removes_effects(qtbot):
    combat = Combat()
    cleric = Combatant(name="Cleric", initiative=10, current_hp=25, max_hp=25)
    fighter = Combatant(name="Fighter", initiative=20, current_hp=30, max_hp=30)
    combat.add_combatant(cleric)
    combat.add_combatant(fighter)
    bless = EffectTemplate(name="Bless", default_duration=10, concentration=True)
    combat.apply_concentration(cleric, [fighter], bless)

    window = MainWindow(combat)
    qtbot.addWidget(window)

    cleric_card = window.combatants_layout.itemAt(0).widget()
    cleric_card.drop_concentration_action.trigger()

    assert fighter.effects == []
    assert window.has_unsaved_changes is True

def test_concentrate_from_card_applies_dialog_choice(qtbot, monkeypatch):
    combat = Combat()
    cleric = Combatant(name="Cleric", initiative=10, current_hp=25, max_hp=25)
    fighter = Combatant(name="Fighter", initiative=20, current_hp=30, max_hp=30)
    combat.add_combatant(cleric)
    combat.add_combatant(fighter)

    window = MainWindow(combat)
    qtbot.addWidget(window)

    class FakeDialog:
        def __init__(self, candidates):
            self.candidates = candidates

        def exec(self):
            return 1

        def create_template(self):
            return EffectTemplate(name="Bless", default_duration=10, concentration=True)

        def selected_targets(self):
            return [fighter]

    monkeypatch.setattr(
        "combat_raven.ui.main_window.ConcentrationDialog",
        FakeDialog,
    )

    cleric_card = window.combatants_layout.itemAt(0).widget()
    cleric_card.concentrate_action.trigger()

    assert len(fighter.effects) == 1
    assert fighter.effects[0].source_id == cleric.id
    assert window.has_unsaved_changes is True

def test_caster_going_down_drops_concentration_if_confirmed(qtbot, monkeypatch):
    combat = Combat()
    cleric = Combatant(name="Cleric", initiative=10, current_hp=7, max_hp=25)
    fighter = Combatant(name="Fighter", initiative=20, current_hp=30, max_hp=30)
    combat.add_combatant(cleric)
    combat.add_combatant(fighter)
    bless = EffectTemplate(name="Bless", default_duration=10, concentration=True)
    combat.apply_concentration(cleric, [fighter], bless)

    window = MainWindow(combat)
    qtbot.addWidget(window)

    monkeypatch.setattr(
        "combat_raven.ui.main_window.QMessageBox.question",
        lambda *args, **kwargs: QMessageBox.StandardButton.Yes,
    )

    cleric_card = window.combatants_layout.itemAt(0).widget()
    cleric_card.amount_input.setValue(10)
    cleric_card.damage_button.click()

    assert fighter.effects == []


def test_caster_going_down_keeps_concentration_if_declined(qtbot, monkeypatch):
    combat = Combat()
    cleric = Combatant(name="Cleric", initiative=10, current_hp=7, max_hp=25)
    fighter = Combatant(name="Fighter", initiative=20, current_hp=30, max_hp=30)
    combat.add_combatant(cleric)
    combat.add_combatant(fighter)
    bless = EffectTemplate(name="Bless", default_duration=10, concentration=True)
    combat.apply_concentration(cleric, [fighter], bless)

    window = MainWindow(combat)
    qtbot.addWidget(window)

    monkeypatch.setattr(
        "combat_raven.ui.main_window.QMessageBox.question",
        lambda *args, **kwargs: QMessageBox.StandardButton.No,
    )

    cleric_card = window.combatants_layout.itemAt(0).widget()
    cleric_card.amount_input.setValue(10)
    cleric_card.damage_button.click()

    assert len(fighter.effects) == 1

def test_combatant_going_down_without_concentration_asks_nothing(qtbot, monkeypatch):
    combat = Combat()
    goblin = Combatant(name="Goblin", initiative=12, current_hp=7, max_hp=7)
    combat.add_combatant(goblin)

    window = MainWindow(combat)
    qtbot.addWidget(window)

    questions = []
    monkeypatch.setattr(
        "combat_raven.ui.main_window.QMessageBox.question",
        lambda *args, **kwargs: questions.append(args),
    )

    goblin_card = window.combatants_layout.itemAt(0).widget()
    goblin_card.amount_input.setValue(10)
    goblin_card.damage_button.click()

    assert questions == []

def test_concentrate_at_full_limit_asks_what_to_drop(qtbot, monkeypatch):
    combat = Combat()
    wizard = Combatant(
        name="Wizard",
        initiative=14,
        current_hp=18,
        max_hp=18,
        concentration_limit=2,
    )
    fighter = Combatant(name="Fighter", initiative=20, current_hp=30, max_hp=30)
    goblin = Combatant(name="Goblin", initiative=12, current_hp=7, max_hp=7)
    for combatant in (wizard, fighter, goblin):
        combat.add_combatant(combatant)
    haste = EffectTemplate(name="Haste", default_duration=10, concentration=True)
    hold_person = EffectTemplate(name="Hold Person", default_duration=10, concentration=True)
    combat.apply_concentration(wizard, [fighter], haste)
    combat.apply_concentration(wizard, [goblin], hold_person)

    window = MainWindow(combat)
    qtbot.addWidget(window)

    fly = EffectTemplate(name="Fly", default_duration=100, concentration=True)

    class FakeDialog:
        def __init__(self, candidates):
            pass

        def exec(self):
            return 1

        def create_template(self):
            return fly

        def selected_targets(self):
            return [wizard]

    monkeypatch.setattr(
        "combat_raven.ui.main_window.ConcentrationDialog",
        FakeDialog,
    )
    monkeypatch.setattr(
        "combat_raven.ui.main_window.QInputDialog.getItem",
        lambda *args, **kwargs: ("Haste", True),
    )

    wizard_card = window.combatants_layout.itemAt(0).widget()
    wizard_card.concentrate_action.trigger()

    assert fighter.effects == []
    assert len(goblin.effects) == 1
    assert [effect.template.name for effect in wizard.effects] == ["Fly"]

def test_concentrate_at_full_limit_cancel_changes_nothing(qtbot, monkeypatch):
    combat = Combat()
    wizard = Combatant(
        name="Wizard",
        initiative=14,
        current_hp=18,
        max_hp=18,
        concentration_limit=2,
    )
    fighter = Combatant(name="Fighter", initiative=20, current_hp=30, max_hp=30)
    goblin = Combatant(name="Goblin", initiative=12, current_hp=7, max_hp=7)
    for combatant in (wizard, fighter, goblin):
        combat.add_combatant(combatant)
    haste = EffectTemplate(name="Haste", default_duration=10, concentration=True)
    hold_person = EffectTemplate(name="Hold Person", default_duration=10, concentration=True)
    combat.apply_concentration(wizard, [fighter], haste)
    combat.apply_concentration(wizard, [goblin], hold_person)

    window = MainWindow(combat)
    qtbot.addWidget(window)

    fly = EffectTemplate(name="Fly", default_duration=100, concentration=True)

    class FakeDialog:
        def __init__(self, candidates):
            pass

        def exec(self):
            return 1

        def create_template(self):
            return fly

        def selected_targets(self):
            return [wizard]

    monkeypatch.setattr(
        "combat_raven.ui.main_window.ConcentrationDialog",
        FakeDialog,
    )
    monkeypatch.setattr(
        "combat_raven.ui.main_window.QInputDialog.getItem",
        lambda *args, **kwargs: ("", False),
    )

    wizard_card = window.combatants_layout.itemAt(0).widget()
    wizard_card.concentrate_action.trigger()

    assert len(fighter.effects) == 1
    assert len(goblin.effects) == 1
    assert wizard.effects == []
    assert window.has_unsaved_changes is False

def test_main_window_edits_a_combatant(qtbot, monkeypatch):
    fighter = Combatant(
        name="Fighter",
        initiative=15,
        current_hp=30,
        max_hp=30,
    )
    combat = Combat()
    combat.add_combatant(fighter)

    window = MainWindow(combat)
    qtbot.addWidget(window)

    received = []

    class FakeDialog:
        def __init__(self, combatant=None):
            received.append(combatant)
            self.combatant = combatant

        def exec(self):
            return 1

        def apply_changes(self):
            self.combatant.initiative = 20

    monkeypatch.setattr(
        "combat_raven.ui.main_window.CombatantDialog",
        FakeDialog,
    )

    window.edit_combatant(fighter)

    assert received == [fighter]
    assert fighter.initiative == 20
    assert window.has_unsaved_changes

def test_main_window_does_not_edit_when_dialog_is_cancelled(qtbot, monkeypatch):
    fighter = Combatant(
        name="Fighter",
        initiative=15,
        current_hp=30,
        max_hp=30,
    )
    combat = Combat()
    combat.add_combatant(fighter)

    window = MainWindow(combat)
    qtbot.addWidget(window)

    class FakeDialog:
        def __init__(self, combatant=None):
            self.combatant = combatant

        def exec(self):
            return 0
        
        def apply_changes(self):
            self.combatant.initiative = 20

    monkeypatch.setattr(
        "combat_raven.ui.main_window.CombatantDialog",
        FakeDialog,
    )

    window.edit_combatant(fighter)

    assert fighter.initiative == 15
    assert window.has_unsaved_changes is False

def test_first_save_asks_for_an_encounter_name(qtbot, monkeypatch, tmp_path):
    combat = Combat()
    repository = CombatRepository(tmp_path)
    window = MainWindow(combat, repository)
    qtbot.addWidget(window)

    monkeypatch.setattr(
        "combat_raven.ui.main_window.QInputDialog.getText",
        lambda *args, **kwargs: ("Cripta de Strahd", True),
    )

    window.save_combat()

    assert combat.name == "Cripta de Strahd"
    assert repository.get_by_id(combat.id).name == "Cripta de Strahd"

def test_cancelling_first_save_saves_nothing(qtbot, monkeypatch, tmp_path):
    combat = Combat()
    repository = CombatRepository(tmp_path)
    window = MainWindow(combat, repository)
    qtbot.addWidget(window)
    window.has_unsaved_changes = True

    monkeypatch.setattr(
        "combat_raven.ui.main_window.QInputDialog.getText",
        lambda *args, **kwargs: ("", False),
    )

    window.save_combat()

    assert repository.get_by_id(combat.id) is None
    assert combat.name == "Unnamed Encounter"
    assert window.has_unsaved_changes

def test_first_save_with_blank_name_keeps_default_name(qtbot, monkeypatch, tmp_path):
    combat = Combat()
    repository = CombatRepository(tmp_path)
    window = MainWindow(combat, repository)
    qtbot.addWidget(window)

    monkeypatch.setattr(
        "combat_raven.ui.main_window.QInputDialog.getText",
        lambda *args, **kwargs: ("   ", True),
    )

    window.save_combat()

    saved = repository.get_by_id(combat.id)

    assert saved is not None
    assert saved.name == "Unnamed Encounter"

def test_closing_is_cancelled_if_the_first_save_is_cancelled(
    qtbot, monkeypatch, tmp_path
):
    repository = CombatRepository(tmp_path)
    combat = Combat()
    window = MainWindow(combat, repository)
    qtbot.addWidget(window)
    window.has_unsaved_changes = True

    class FakeDialog:
        selected_action = "save"

        def exec(self):
            return 1

    monkeypatch.setattr(
        "combat_raven.ui.main_window.UnsavedChangesDialog",
        FakeDialog,
    )
    monkeypatch.setattr(
        "combat_raven.ui.main_window.QInputDialog.getText",
        lambda *args, **kwargs: ("", False),
    )

    event = QCloseEvent()
    window.closeEvent(event)

    assert event.isAccepted() is False

def test_new_combat_stops_if_the_first_save_is_cancelled(
    qtbot, monkeypatch, tmp_path
):
    repository = CombatRepository(tmp_path)
    combat = Combat()
    window = MainWindow(combat, repository)
    qtbot.addWidget(window)
    window.has_unsaved_changes = True

    monkeypatch.setattr(
        "combat_raven.ui.main_window.QInputDialog.getText",
        lambda *args, **kwargs: ("", False),
    )

    window.new_combat()
    window.unsaved_changes_dialog.save_button.click()

    assert window.has_unsaved_changes is True

def test_open_combat_stops_if_the_first_save_is_cancelled(
    qtbot, monkeypatch, tmp_path
):
    repository = CombatRepository(tmp_path)
    combat = Combat()
    window = MainWindow(combat, repository)
    qtbot.addWidget(window)
    window.has_unsaved_changes = True

    monkeypatch.setattr(
        "combat_raven.ui.main_window.QInputDialog.getText",
        lambda *args, **kwargs: ("", False),
    )

    window.open_combat()
    window.unsaved_changes_dialog.save_button.click()

    assert window.has_unsaved_changes is True

def test_closing_with_discard_closes_without_saving(qtbot, monkeypatch, tmp_path):
    repository = CombatRepository(tmp_path)
    combat = Combat(name="Cripta de Strahd")
    window = MainWindow(combat, repository)
    qtbot.addWidget(window)
    window.has_unsaved_changes = True

    class FakeDialog:
        selected_action = "discard"

        def exec(self):
            return 1

    monkeypatch.setattr(
        "combat_raven.ui.main_window.UnsavedChangesDialog",
        FakeDialog,
    )

    event = QCloseEvent()
    window.closeEvent(event)

    assert event.isAccepted() is True
    assert repository.get_by_id(combat.id) is None

def test_no_combatant_is_current_before_the_combat_starts(qtbot):
    combat = Combat()
    pepe = Combatant(name="Pepe", initiative=2, current_hp=51, max_hp=51)
    combat.add_combatant(pepe)

    window = MainWindow(combat)
    qtbot.addWidget(window)

    card = window.combatants_layout.itemAt(0).widget()

    assert card.property("current") is False
    assert window.current_turn_label.text() == "COMBAT NOT STARTED"

    window.start_combat()

    card = window.combatants_layout.itemAt(0).widget()

    assert card.property("current") is True
    assert window.current_turn_label.text() == "CURRENT TURN: Pepe"

def test_main_window_shows_raven_logo_and_title(qtbot):
    window = MainWindow(Combat())
    qtbot.addWidget(window)

    assert not window.logo_label.pixmap().isNull()
    assert window.title_label.text() == "Combat Raven"

def test_save_to_library_stores_a_template(qtbot, monkeypatch, tmp_path):
    storage = ParticipantStorage(tmp_path / "participants.json")
    combat = Combat(name="Cripta de Strahd")
    wizard = Combatant(
        name="Wizard",
        initiative=15,
        current_hp=6,
        max_hp=18,
        concentration_limit=2,
    )
    combat.add_combatant(wizard)

    window = MainWindow(combat, participant_storage=storage)
    qtbot.addWidget(window)

    monkeypatch.setattr(
        "combat_raven.ui.main_window.QInputDialog.getInt",
        lambda *args, **kwargs: (3, True),
    )

    window.save_to_library(wizard)

    saved = storage.load().get_by_name("Wizard")

    assert saved is not None
    assert saved.max_hp == 18
    assert saved.concentration_limit == 2
    assert saved.initiative_bonus == 3

def test_card_menu_saves_combatant_to_library(qtbot, monkeypatch, tmp_path):
    storage = ParticipantStorage(tmp_path / "participants.json")
    combat = Combat()
    goblin = Combatant(name="Goblin", initiative=12, current_hp=7, max_hp=7)
    combat.add_combatant(goblin)

    window = MainWindow(combat, participant_storage=storage)
    qtbot.addWidget(window)

    monkeypatch.setattr(
        "combat_raven.ui.main_window.QInputDialog.getInt",
        lambda *args, **kwargs: (2, True),
    )

    card = window.combatants_layout.itemAt(0).widget()
    card.save_to_library_action.trigger()

    assert storage.load().get_by_name("Goblin") is not None

def test_from_library_adds_numbered_copies(qtbot, monkeypatch, tmp_path):
    storage = ParticipantStorage(tmp_path / "participants.json")
    library = ParticipantRepository()
    library.add(
        ParticipantTemplate(
            name="Goblin",
            combatant_type=CombatantType.ENEMY,
            max_hp=7,
        )
    )
    storage.save(library)

    combat = Combat()
    window = MainWindow(combat, participant_storage=storage)
    qtbot.addWidget(window)

    class FakeDialog:
        def __init__(self, templates, parent=None):
            self.templates = templates
            self.count_input = QSpinBox()
            self.count_input.setValue(3)
            self.initiative_input = QSpinBox()
            self.initiative_input.setValue(14)

        def exec(self):
            return 1

        def selected_template(self):
            return self.templates[0]

    monkeypatch.setattr(
        "combat_raven.ui.main_window.LibraryDialog",
        FakeDialog,
    )

    window.open_library_dialog()

    assert [c.name for c in combat.combatants] == ["Goblin 1", "Goblin 2", "Goblin 3"]
    assert all(c.initiative == 14 for c in combat.combatants)
    assert window.has_unsaved_changes
    assert window.combatants_layout.count() == 3
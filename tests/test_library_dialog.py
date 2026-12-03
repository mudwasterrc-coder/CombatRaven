from combat_raven.models.combatant import CombatantType
from combat_raven.models.participant_template import ParticipantTemplate
from combat_raven.ui.library_dialog import LibraryDialog


def make_templates() -> list[ParticipantTemplate]:
    return [
        ParticipantTemplate(
            name="Goblin",
            combatant_type=CombatantType.ENEMY,
            max_hp=7,
            initiative_bonus=2,
        ),
        ParticipantTemplate(
            name="Wizard",
            combatant_type=CombatantType.ALLY,
            max_hp=18,
            initiative_bonus=3,
        ),
    ]


def test_library_dialog_lists_templates(qtbot):
    dialog = LibraryDialog(make_templates())
    qtbot.addWidget(dialog)

    names = [
        dialog.template_list.item(row).text()
        for row in range(dialog.template_list.count())
    ]

    assert names == ["Goblin", "Wizard"]

def test_selecting_a_template_proposes_initiative(qtbot):
    dialog = LibraryDialog(make_templates(), d20=lambda: 12)
    qtbot.addWidget(dialog)

    dialog.template_list.setCurrentRow(1)

    assert dialog.initiative_input.value() == 15

def test_library_dialog_rolls_a_real_d20_without_a_given_die(qtbot):
    dialog = LibraryDialog(make_templates())
    qtbot.addWidget(dialog)

    dialog.template_list.setCurrentRow(0)

    assert 3 <= dialog.initiative_input.value() <= 22

def test_roll_button_rerolls_initiative(qtbot):
    rolls = iter([5, 18])
    dialog = LibraryDialog(make_templates(), d20=lambda: next(rolls))
    qtbot.addWidget(dialog)

    dialog.template_list.setCurrentRow(0)
    assert dialog.initiative_input.value() == 7

    dialog.roll_button.click()
    assert dialog.initiative_input.value() == 20

def test_library_dialog_returns_the_dms_choice(qtbot):
    dialog = LibraryDialog(make_templates(), d20=lambda: 10)
    qtbot.addWidget(dialog)

    accepted = []
    dialog.accepted.connect(lambda: accepted.append(True))

    dialog.template_list.setCurrentRow(0)
    dialog.count_input.setValue(3)
    dialog.initiative_input.setValue(16)

    dialog.add_button.click()

    assert accepted == [True]
    assert dialog.selected_template().name == "Goblin"
    assert dialog.count_input.value() == 3
    assert dialog.initiative_input.value() == 16

def test_add_without_a_template_does_nothing(qtbot):
    dialog = LibraryDialog(make_templates())
    qtbot.addWidget(dialog)

    accepted = []
    dialog.accepted.connect(lambda: accepted.append(True))

    dialog.add_button.click()

    assert accepted == []
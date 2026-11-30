from combat_raven.models.combatant import Combatant
from combat_raven.ui.combatant_widget import CombatantWidget
from combat_raven.models.combat import Combat
from combat_raven.models.effect import Effect
from combat_raven.models.effect_template import EffectTemplate

from PySide6.QtCore import QPoint
from PySide6.QtCore import Qt
from PySide6.QtGui import QMouseEvent


def test_combatant_widget_can_use_reaction(qtbot):
    fighter = Combatant(
        name="Fighter",
        initiative=15,
        current_hp=30,
        max_hp=30,
    )

    widget = CombatantWidget(fighter)
    qtbot.addWidget(widget)

    assert fighter.can_react() is True

    widget.use_reaction_button.click()

    assert fighter.can_react() is False

def test_combatant_widget_disables_reaction_button_after_use(qtbot):
    fighter = Combatant(
        name="Fighter",
        initiative=15,
        current_hp=30,
        max_hp=30,
    )

    widget = CombatantWidget(fighter)
    qtbot.addWidget(widget)

    widget.use_reaction_button.click()

    assert fighter.can_react() is False
    assert widget.use_reaction_button.isEnabled() is False

def test_combatant_widget_enables_reaction_button_after_reset(qtbot):
    fighter = Combatant(
        name="Fighter",
        initiative=15,
        current_hp=30,
        max_hp=30,
    )

    widget = CombatantWidget(fighter)
    qtbot.addWidget(widget)

    widget.use_reaction_button.click()

    assert fighter.can_react() is False
    assert widget.use_reaction_button.isEnabled() is False

    fighter.reset_reaction()
    widget.refresh()

    assert fighter.can_react() is True
    assert widget.use_reaction_button.isEnabled() is True

def test_combatant_widget_refreshes_reaction_after_next_turn(qtbot):
    fighter = Combatant(
        name="Fighter",
        initiative=15,
        current_hp=30,
        max_hp=30,
    )

    fighter.use_reaction()

    combat = Combat()
    combat.add_combatant(fighter)
    combat.start()

    widget = CombatantWidget(fighter)
    qtbot.addWidget(widget)

    assert fighter.can_react() is False
    assert widget.use_reaction_button.isEnabled() is False

    combat.next_turn()
    widget.refresh()

    assert fighter.can_react() is True
    assert widget.use_reaction_button.isEnabled() is True

def test_combatant_widget_displays_legendary_action_usage(qtbot):
    fighter = Combatant(
        name="Fighter",
        initiative=15,
        current_hp=30,
        max_hp=30,
        legendary_action_limit=3,
    )

    widget = CombatantWidget(fighter)
    qtbot.addWidget(widget)

    assert widget.legendary_action_label.text() == "Legendary Actions: 0 / 3"

def test_combatant_widget_updates_legendary_action_usage(qtbot):
    fighter = Combatant(
        name="Fighter",
        initiative=15,
        current_hp=30,
        max_hp=30,
        legendary_action_limit=3,
    )

    widget = CombatantWidget(fighter)
    qtbot.addWidget(widget)

    fighter.use_legendary_action()
    widget.refresh()

    assert (
        widget.legendary_action_label.text()
        == "Legendary Actions: 1 / 3"
    )

def test_combatant_widget_can_use_legendary_action(qtbot):
    fighter = Combatant(
        name="Fighter",
        initiative=15,
        current_hp=30,
        max_hp=30,
        legendary_action_limit=3,
    )

    widget = CombatantWidget(fighter)
    qtbot.addWidget(widget)

    widget.use_legendary_action_button.click()

    assert fighter.legendary_actions_used == 1
    assert (
        widget.legendary_action_label.text()
        == "Legendary Actions: 1 / 3"
    )

def test_combatant_widget_disables_legendary_action_button_at_limit(qtbot):
    fighter = Combatant(
        name="Fighter",
        initiative=15,
        current_hp=30,
        max_hp=30,
        legendary_action_limit=3,
    )

    widget = CombatantWidget(fighter)
    qtbot.addWidget(widget)

    widget.use_legendary_action_button.click()
    widget.use_legendary_action_button.click()
    widget.use_legendary_action_button.click()

    assert fighter.legendary_actions_used == 3
    assert widget.use_legendary_action_button.isEnabled() is False

def test_combatant_widget_has_remove_button(qtbot):
    fighter = Combatant(
        name="Fighter",
        initiative=15,
        current_hp=30,
        max_hp=30,
    )

    widget = CombatantWidget(fighter)
    qtbot.addWidget(widget)

    assert widget.remove_action.text() == "REMOVE"

def test_combatant_widget_emits_remove_request(qtbot):
    fighter = Combatant(
        name="Fighter",
        initiative=15,
        current_hp=30,
        max_hp=30,
    )

    widget = CombatantWidget(fighter)
    qtbot.addWidget(widget)

    received = []

    widget.remove_requested.connect(received.append)

    widget.remove_action.trigger()

    assert received == [fighter]

def test_combatant_widget_can_request_move(qtbot):
    fighter = Combatant(
        name="Fighter",
        initiative=15,
        current_hp=30,
        max_hp=30,
    )

    widget = CombatantWidget(fighter)
    qtbot.addWidget(widget)

    received = []

    widget.move_requested.connect(
        lambda combatant, index: received.append(
            (combatant, index)
        )
    )

    widget.request_move(2)

    assert received == [(fighter, 2)]

def test_combatant_widget_stores_drag_start_position(qtbot):
    fighter = Combatant(
        name="Fighter",
        initiative=15,
        current_hp=30,
        max_hp=30,
    )

    widget = CombatantWidget(fighter)
    qtbot.addWidget(widget)

    assert widget.drag_start_position is None

def test_combatant_widget_stores_mouse_press_position(qtbot):
    fighter = Combatant(
        name="Fighter",
        initiative=15,
        current_hp=30,
        max_hp=30,
    )

    widget = CombatantWidget(fighter)
    qtbot.addWidget(widget)

    widget.show()

    position = QPoint(20, 30)

    qtbot.mousePress(
        widget,
        Qt.MouseButton.LeftButton,
        pos=position,
    )

    assert widget.drag_start_position == position

def test_combatant_widget_does_not_start_drag_for_small_mouse_move(
        qtbot,
):
    fighter = Combatant(
        name="Fighter",
        initiative=15,
        current_hp=30,
        max_hp=30,
    )

    widget = CombatantWidget(fighter)
    qtbot.addWidget(widget)

    widget.drag_start_position = QPoint(20, 30)

    position = QPoint(21, 31)  # Small move, should not trigger drag

    assert not widget.should_start_drag(position)

def test_combatant_widget_starts_drag_for_large_mouse_move(qtbot):
    fighter = Combatant(
        name="Fighter",
        initiative=15,
        current_hp=30,
        max_hp=30,
    )

    widget = CombatantWidget(fighter)
    qtbot.addWidget(widget)

    widget.drag_start_position = QPoint(20, 30)

    position = QPoint(50, 60)

    assert widget.should_start_drag(position)

def test_combatant_widget_requests_drag_for_large_mouse_move(qtbot):
    fighter = Combatant(
        name="Fighter",
        initiative=15,
        current_hp=30,
        max_hp=30,
    )

    widget = CombatantWidget(fighter)
    qtbot.addWidget(widget)

    widget.drag_start_position = QPoint(20, 30)

    called = []

    def fake_start_drag():
        called.append(True)

    widget.start_drag = fake_start_drag

    widget.mouseMoveEvent(
        QMouseEvent(
            QMouseEvent.Type.MouseMove,
            QPoint(50, 60),
            Qt.MouseButton.NoButton,
            Qt.MouseButton.LeftButton,
            Qt.KeyboardModifier.NoModifier
        )
    )

    assert called == [True]

def test_combatant_widget_can_create_drag(qtbot):
    fighter = Combatant(
        name="Fighter",
        initiative=15,
        current_hp=30,
        max_hp=30,
    )

    widget = CombatantWidget(fighter)
    qtbot.addWidget(widget)

    drag = widget.create_drag()

    assert drag.source() is widget

def test_combatant_widget_starts_drag(qtbot):
    fighter = Combatant(
        name="Fighter",
        initiative=15,
        current_hp=30,
        max_hp=30,
    )

    widget = CombatantWidget(fighter)
    qtbot.addWidget(widget)

    executed = []

    class FakeDrag:
        def exec(self):
            executed.append(True)

    widget.create_drag = lambda: FakeDrag()

    widget.start_drag()

    assert executed == [True]

def test_combatant_widget_drag_has_mime_data(qtbot):
    fighter = Combatant(
        name="Fighter",
        initiative=15,
        current_hp=30,
        max_hp=30,
    )

    widget = CombatantWidget(fighter)
    qtbot.addWidget(widget)

    drag = widget.create_drag()

    assert drag.mimeData() is not None

def test_combatant_widget_emits_changed_when_reaction_is_used(qtbot):
    fighter = Combatant(name="Fighter", initiative=15, current_hp=30, max_hp=30)
    widget = CombatantWidget(fighter)
    qtbot.addWidget(widget)

    received = []
    widget.changed.connect(lambda: received.append(True))

    widget.use_reaction_button.click()

    assert received == [True]

def test_combatant_widget_emits_changed_when_legendary_action_is_used(qtbot):
    strahd = Combatant(
        name="Strahd",
        initiative=22,
        current_hp=350,
        max_hp=350,
        legendary_action_limit=3,
    )
    widget = CombatantWidget(strahd)
    qtbot.addWidget(widget)

    received = []
    widget.changed.connect(lambda: received.append(True))

    widget.use_legendary_action_button.click()

    assert received == [True]

def test_combatant_widget_damage_button_reduces_hp(qtbot):
    goblin = Combatant(name="Goblin", initiative=12, current_hp=7, max_hp=7)
    widget = CombatantWidget(goblin)
    qtbot.addWidget(widget)

    widget.amount_input.setValue(3)
    widget.damage_button.click()

    assert goblin.current_hp == 4
    assert widget.hp_label.text() == "HP: 4 / 7"

def test_combatant_widget_heal_button_restores_hp(qtbot):
    goblin = Combatant(name="Goblin", initiative=12, current_hp=2, max_hp=7)
    widget = CombatantWidget(goblin)
    qtbot.addWidget(widget)

    widget.amount_input.setValue(3)
    widget.heal_button.click()

    assert goblin.current_hp == 5
    assert widget.hp_label.text() == "HP: 5 / 7"

def test_combatant_widget_resets_amount_after_damage(qtbot):
    goblin = Combatant(name="Goblin", initiative=12, current_hp=7, max_hp=7)
    widget = CombatantWidget(goblin)
    qtbot.addWidget(widget)

    widget.amount_input.setValue(3)
    widget.damage_button.click()

    assert widget.amount_input.value() == 0

def test_combatant_widget_resets_amount_after_healing(qtbot):
    goblin = Combatant(name="Goblin", initiative=12, current_hp=2, max_hp=7)
    widget = CombatantWidget(goblin)
    qtbot.addWidget(widget)

    widget.amount_input.setValue(3)
    widget.heal_button.click()

    assert widget.amount_input.value() == 0

def test_combatant_widget_shows_down_at_zero_hp(qtbot):
    goblin = Combatant(name="Goblin", initiative=12, current_hp=7, max_hp=7)
    widget = CombatantWidget(goblin)
    qtbot.addWidget(widget)

    widget.amount_input.setValue(7)
    widget.damage_button.click()

    assert widget.hp_label.text() == "HP: 0 / 7 (DOWN)"

def test_combatant_widget_enter_applies_damage(qtbot):
    goblin = Combatant(name="Goblin", initiative=12, current_hp=7, max_hp=7)
    widget = CombatantWidget(goblin)
    qtbot.addWidget(widget)

    widget.amount_input.setValue(3)
    qtbot.keyClick(widget.amount_input, Qt.Key.Key_Return)

    assert goblin.current_hp == 4

def test_combatant_widget_shows_effects_with_remaining_rounds(qtbot):
    fighter = Combatant(name="Fighter", initiative=20, current_hp=30, max_hp=30)
    fighter.add_effect(
        Effect.from_template(EffectTemplate(name="Bless", default_duration=10))
    )
    fighter.add_effect(
        Effect.from_template(EffectTemplate(name="Rage", default_duration=8))
    )

    widget = CombatantWidget(fighter)
    qtbot.addWidget(widget)

    assert widget.effects_label.text() == "Bless (10), Rage (8)"

def test_combatant_widget_shows_infinity_for_effects_without_duration(qtbot):
    wizard = Combatant(name="Wizard", initiative=14, current_hp=18, max_hp=18)
    wizard.add_effect(
        Effect.from_template(EffectTemplate(name="Hex", default_duration=None))
    )
    wizard.add_effect(
        Effect.from_template(EffectTemplate(name="Bless", default_duration=10))
    )

    widget = CombatantWidget(wizard)
    qtbot.addWidget(widget)

    assert widget.effects_label.text() == "Hex (∞), Bless (10)"

def test_combatant_widget_shows_what_it_is_concentrating_on(qtbot):
    wizard = Combatant(name="Wizard", initiative=14, current_hp=18, max_hp=18)

    concentrating = CombatantWidget(
        wizard,
        concentrating_on=["Haste", "Hold Person"],
    )
    idle = CombatantWidget(wizard)
    qtbot.addWidget(concentrating)
    qtbot.addWidget(idle)

    assert concentrating.concentration_label.text() == "Concentrating: Haste, Hold Person"
    assert idle.concentration_label.text() == ""

def test_combatant_widget_shows_who_sustains_each_effect(qtbot):
    fighter = Combatant(name="Fighter", initiative=20, current_hp=30, max_hp=30)
    bless = Effect.from_template(
        EffectTemplate(name="Bless", default_duration=10, concentration=True)
    )
    bless.source_id = "cleric-id"
    fighter.add_effect(bless)
    fighter.add_effect(
        Effect.from_template(EffectTemplate(name="Rage", default_duration=8))
    )

    widget = CombatantWidget(fighter, source_names={"cleric-id": "Cleric"})
    qtbot.addWidget(widget)

    assert widget.effects_label.text() == "Bless (10) from Cleric, Rage (8)"

def test_drop_concentration_button_is_enabled_only_when_concentrating(qtbot):
    wizard = Combatant(name="Wizard", initiative=14, current_hp=18, max_hp=18)

    concentrating = CombatantWidget(wizard, concentrating_on=["Haste"])
    idle = CombatantWidget(wizard)
    qtbot.addWidget(concentrating)
    qtbot.addWidget(idle)

    assert concentrating.drop_concentration_action.isEnabled() is True
    assert idle.drop_concentration_action.isEnabled() is False

def test_drop_concentration_button_requests_dropping(qtbot):
    wizard = Combatant(name="Wizard", initiative=14, current_hp=18, max_hp=18)
    widget = CombatantWidget(wizard, concentrating_on=["Haste"])
    qtbot.addWidget(widget)

    received = []
    widget.drop_concentration_requested.connect(received.append)

    widget.drop_concentration_action.trigger()

    assert received == [wizard]

def test_concentrate_action_triggered_requests_concentration(qtbot):
    cleric = Combatant(name="Cleric", initiative=10, current_hp=25, max_hp=25)
    widget = CombatantWidget(cleric)
    qtbot.addWidget(widget)

    received = []
    widget.concentrate_requested.connect(received.append)

    widget.concentrate_action.trigger()

    assert received == [cleric]

def test_combatant_widget_emits_went_down_when_reaching_zero_hp(qtbot):
    cleric = Combatant(name="Cleric", initiative=10, current_hp=7, max_hp=25)
    widget = CombatantWidget(cleric)
    qtbot.addWidget(widget)

    received = []
    widget.went_down.connect(received.append)

    widget.amount_input.setValue(10)
    widget.damage_button.click()
    widget.amount_input.setValue(5)
    widget.damage_button.click()

    assert received == [cleric]

def test_combatant_widget_can_request_edit(qtbot):
    fighter = Combatant(
        name="Fighter",
        initiative=15,
        current_hp=30,
        max_hp=30,
    )

    widget = CombatantWidget(fighter)
    qtbot.addWidget(widget)

    received = []

    widget.edit_requested.connect(received.append)

    widget.edit_action.trigger()

    assert received == [fighter]
    assert widget.edit_action in widget.menu_button.menu().actions()

def test_combatant_widget_exposes_state_for_styling(qtbot):
    fallen = Combatant(name="Fighter", initiative=15, current_hp=0, max_hp=30)
    fallen_widget = CombatantWidget(fallen, is_current=True)
    qtbot.addWidget(fallen_widget)

    assert fallen_widget.property("current") is True
    assert fallen_widget.property("down") is True

    rogue = Combatant(name="Rogue", initiative=12, current_hp=20, max_hp=20)
    rogue_widget = CombatantWidget(rogue)
    qtbot.addWidget(rogue_widget)

    assert rogue_widget.property("current") is False
    assert rogue_widget.property("down") is False

def test_combatant_widget_hides_empty_effect_and_concentration_labels(qtbot):
    fighter = Combatant(name="Fighter", initiative=15, current_hp=30, max_hp=30)
    plain_widget = CombatantWidget(fighter)
    qtbot.addWidget(plain_widget)

    assert plain_widget.effects_label.isHidden()
    assert plain_widget.concentration_label.isHidden()

    combat = Combat()
    cleric = Combatant(name="Cleric", initiative=10, current_hp=25, max_hp=25)
    combat.add_combatant(cleric)
    bless = EffectTemplate(name="Bless", default_duration=10, concentration=True)
    combat.apply_concentration(cleric, [cleric], bless)

    cleric_widget = CombatantWidget(cleric, concentrating_on=["Bless"])
    qtbot.addWidget(cleric_widget)

    assert not cleric_widget.effects_label.isHidden()
    assert not cleric_widget.concentration_label.isHidden()

def test_combatant_widget_hides_legendary_actions_without_limit(qtbot):
    fighter = Combatant(name="Fighter", initiative=15, current_hp=30, max_hp=30)
    fighter_widget = CombatantWidget(fighter)
    qtbot.addWidget(fighter_widget)

    assert fighter_widget.legendary_action_label.isHidden()
    assert fighter_widget.use_legendary_action_button.isHidden()

    strahd = Combatant(
        name="Strahd",
        initiative=22,
        current_hp=350,
        max_hp=350,
        legendary_action_limit=3,
    )
    strahd_widget = CombatantWidget(strahd)
    qtbot.addWidget(strahd_widget)

    assert not strahd_widget.legendary_action_label.isHidden()
    assert not strahd_widget.use_legendary_action_button.isHidden()

def test_combatant_widget_shows_hp_bar(qtbot):
    aaron = Combatant(name="Aaron", initiative=18, current_hp=41, max_hp=87)
    widget = CombatantWidget(aaron)
    qtbot.addWidget(widget)

    assert widget.hp_bar.maximum() == 87
    assert widget.hp_bar.value() == 41

    widget.amount_input.setValue(10)
    widget.damage_button.click()

    assert widget.hp_bar.value() == 31

def test_hp_bar_exposes_health_state_for_styling(qtbot):
    aaron = Combatant(name="Aaron", initiative=18, current_hp=41, max_hp=87)
    widget = CombatantWidget(aaron)
    qtbot.addWidget(widget)

    assert widget.hp_bar.property("health") == "bloodied"

    widget.amount_input.setValue(41)
    widget.damage_button.click()

    assert widget.hp_bar.property("health") == "down"

def test_combatant_widget_shows_health_tag(qtbot):
    aaron = Combatant(name="Aaron", initiative=18, current_hp=87, max_hp=87)
    widget = CombatantWidget(aaron)
    qtbot.addWidget(widget)

    assert widget.health_tag.isHidden()

    widget.amount_input.setValue(50)
    widget.damage_button.click()

    assert not widget.health_tag.isHidden()
    assert widget.health_tag.text() == "BLOODIED"
    assert widget.health_tag.property("health") == "bloodied"

    widget.amount_input.setValue(37)
    widget.damage_button.click()

    assert widget.health_tag.text() == "DOWN"

def test_combatant_widget_can_request_save_to_library(qtbot):
    fighter = Combatant(name="Fighter", initiative=15, current_hp=30, max_hp=30)
    widget = CombatantWidget(fighter)
    qtbot.addWidget(widget)

    received = []
    widget.save_to_library_requested.connect(received.append)

    widget.save_to_library_action.trigger()

    assert received == [fighter]
    assert widget.save_to_library_action in widget.menu_button.menu().actions()
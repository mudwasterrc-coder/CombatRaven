# Development Log

## 2026-07-23

### Feature

Effects now advance automatically when a combatant's turn begins.

### Tests

Added:

- test_next_turn_advances_new_current_combatants_effects()

### Result

12 tests passing.

### Notes

Combat now coordinates turn flow while Combatant remains responsible for managing its own active effects.

## 2026-07-23

### Added
- Reaction management for Combatant.
- Reaction reset at turn start.
- Concentration state management.

### Tests
- Added unit tests for reactions.
- Added integration test for turn-start reaction reset.
- Added unit tests for concentration state.

Status:
15 tests passing.

## 2026-09-28

### Fixed (branch fix/core-bugs)
- Combatants and effects compare by identity (duplicate goblins / Bless removed correctly).
- Combat storage now persists legendary action limit, legendary actions used, reaction and concentration target.
- Effects without duration no longer crash when advancing turns.
- Next turn with no combatants does nothing instead of crashing.
- Sorting by initiative keeps the turn on the same combatant.

### Tests
218 passing.

### Next
UI bugs: unsaved changes (ADD / END TURN / closeEvent), rename CANCEL, rename overwritten on save, default current HP 0.

## 2026-09-29

### Fixed (branch fix/ui-bugs)
- Unsaved changes flag is set by ADD COMBATANT, END TURN, reactions and legendary actions (CombatantWidget.changed signal).
- Closing the window asks what to do with unsaved changes (SAVE / DISCARD / CANCEL).
- Rename dialog CANCEL button works.
- Renaming the open encounter keeps MainWindow in sync (OpenCombatDialog.combat_renamed signal).
- Current HP follows max HP in the combatant dialog.

### Refactor
- Extracted open combat dialog setup into a single method.

### Tests
228 passing. Replaced a cancel test that could never fail.

### Next
- Phase 2: damage/healing from the UI, START button, apply/remove effects.
- Pending: new concentration should end the previous one, drag down off by one, label borders, compact cards, app starts with demo combat / unnamed save.

## 2026-10-02

### Added (branch feature/damage-healing)
- Damage and healing from each combatant card (amount input + DAMAGE / HEAL buttons).
- Enter in the amount input applies damage (lineEdit returnPressed, not editingFinished, to avoid accidental damage on focus loss).
- Amount resets to 0 after applying damage or healing.
- HP label shows "(DOWN)" at 0 HP.

### Changed
- Renamed Combatant.is_dead to is_down (0 HP means unconscious for PCs, not always dead).
- Fixed .gitignore rules.

### Refactor
- Shared HP change follow-up between damage and healing.

### Tests
235 passing.

### Next
- START button to begin combat from the UI.
- Apply / remove effects from the UI.

## 2026-10-07

### Added (branch feature/start-combat)
- START COMBAT button: sorts by initiative, sets round 1, marks unsaved changes.
- START is enabled only before the combat starts and when there are combatants.
- END TURN is enabled only after the combat starts.

### Fixed
- Combat.start() does nothing when there are no combatants (avoids a stuck "started" empty encounter).

### Tests
240 passing.

### Next
- Apply / remove effects from the UI.
- Pending: new concentration should end the previous one, drag down off by one, label borders, compact cards, app starts with demo combat / unnamed save.

## 2026-10-08 to 2026-10-13

### Added (branch feature/concentration)
- Each combatant has its own id.
- Effects know who sustains them (source_id) and which casting they belong to (concentration_id).
- Combat.apply_concentration: one effect copy per target; with limit 1 the new concentration ends the previous one.
- Combat.drop_concentration (all of a caster's) and drop_concentration_by_id (a single one).
- Combatant.concentration_limit (Dual-Focused = 2). At a higher limit the model refuses and the UI must ask what to drop.
- Concentration ids and links are saved and loaded.
- Combatant cards show effects with remaining rounds, "∞" for effects without duration.

### Removed
- Old Combatant-held concentration API (replaced by the Combat-level model, see ADR-004).

### Tests
247 passing.

### Next
- Card for the caster shows "Concentrating: ..." (needs combat context in the widget).
- CONCENTRATE dialog (name, duration, targets) and DROP CONCENTRATION button.
- Ask to drop concentration when a concentrating caster drops to 0 HP.

## 2026-10-16

### Added (branch feature/concentration)
- Combat.concentration_names_of(caster).
- Combatant cards show "Concentrating: ..." (caster) and "Bless (10) from Cleric" (targets).
  Design: cards stay dumb; MainWindow asks the Combat and passes plain data (ADR-004, option B).
- DROP CONCENTRATION button on cards: enabled only when concentrating, emits a request, MainWindow drops it.
- ConcentrationDialog (WIP): effect name and rounds; 0 rounds shows "∞" and means no limit.

### Tests
257 passing.

### Next
- ConcentrationDialog: targets with checkboxes, APPLY / CANCEL. (Decided: opens at ∞ by default.)
- CONCENTRATE button on cards opening the dialog.
- Dual-Focused: ask what to drop when at the limit.
- Ask to drop concentration when a concentrating caster drops to 0 HP.

## 2026-10-22

### Added (branch feature/concentration)
- ConcentrationDialog complete: effect name, rounds (∞ by default), targets with checkboxes,
  APPLY (requires a name and at least one target) and CANCEL.
- CONCENTRATE button on combatant cards: emits a request; MainWindow opens the dialog with
  all combatants as candidates (the caster can target themselves) and applies the concentration.
- Full concentration flow is now usable in the app: apply, see it on cards, rounds tick, drop.

### Tests
265 passing.

### Next
- Dual-Focused in the UI: when apply_concentration raises at a multi-concentration limit,
  ask which concentration to drop first. Also a way to set concentration_limit when creating a combatant.
- Ask to drop concentration when a concentrating caster drops to 0 HP.
- Merge feature/concentration into main.

## 2026-10-23

### Added
- When a concentrating caster drops to 0 HP, MainWindow asks whether to drop the concentration
  (branch feature/down-concentration-prompt). Combatant cards emit went_down only on the
  transition to 0 HP.
- Concentration slots field in the combatant dialog (Dual-Focused = 2).
- At a multi-concentration limit, CONCENTRATE asks which concentration to drop (QInputDialog),
  drops it and applies the new one; cancelling changes nothing (branch feature/dual-focused-ui).
- Combat.concentrations_of(caster): concentration id → name. concentration_names_of now uses it.

### Tests
273 passing.

### Next
- Concentration is feature-complete. Remaining ideas from ADR-004: Dual-Focused round counter
  and save DC display, concentration save DC hint when a concentrating caster takes damage.
- Pending from earlier: drag down off by one, label borders, compact cards,
  app starts with demo combat / unnamed save, participant library (AddParticipantDialog).

## 2026-11-13

### Added
- Edit an existing combatant from its card (EDIT button). CombatantDialog takes an optional
  combatant: prefills its values, applies changes to the same object (keeps id, effects and
  concentrations), shows "Edit Combatant" / SAVE. Cancelling changes nothing.
- Raven night redesign mockup (dark theme, compact rows, "⋯" menu).
- Raven night theme (stage 1 of the redesign): dark QSS in ui/theme.py applied at startup;
  cards expose "current" and "down" as properties instead of setting their own stylesheet
  (also fixes the borders around every label).
- pyproject declares dependencies: `pip install -e ".[dev]"` sets up any machine.
- Stage 2 of the redesign (branch feature/compact-card): card laid out as a row,
  empty effect/concentration labels hidden, legendary actions hidden without a limit,
  HP bar colored by health state.
- Combatant.health_state: healthy, bloodied (≤ 50%), critical (≤ 25%), down.

### Tests
286 passing.

### Next
- Stage 2, continued: BLOODIED/CRITICAL/DOWN tags on the card, "⋯" menu,
  top bar (New/Open/Save) and turn bar, Cinzel + raven logo.

## 2026-11-17

### Added
- Health tag next to the combatant's name: BLOODIED / CRITICAL / DOWN, colored by the theme,
  hidden while healthy (branch feature/health-tags).

### Tests
287 passing.

### Next
- "⋯" menu on each card (cards overflow on narrow windows because of the 6 buttons).
- Top bar (New/Open/Save) and turn bar, Cinzel + raven logo.
- Bug: legendary actions should reset at the start of the creature's own turn,
  not for everyone at the start of the round (same rule in 2014 and 2024).
- Start with an empty combat (remove the Aaron/Strahd demo from main.py) and ask for
  an encounter name on the first save.
- Participant library (AddParticipantDialog) to add saved PCs and monsters.
- Edition-friendly conditions: free text plus suggested lists (2014 / 2024), exhaustion counter.
- Later, before publishing: choose a license, SRD 5.2 attribution, packaging (PyInstaller).

## 2026-11-18

### Fixed
- Legendary actions are regained at the start of the creature's own turn, not for everyone
  at the start of the round (same rule in 2014 and 2024).
- Cancelling the encounter name no longer loses the combat: closing, NEW ENCOUNTER and
  OPEN ENCOUNTER stop if the save didn't happen.
- DISCARD closes the window again (new test covers it).
- main.py entry point restored (lost when build_window was split out).

### Added
- The app starts with an empty combat (Aaron/Strahd demo removed). main.py split into
  build_window() (testable) and main().
- First save of an unnamed encounter asks for a name. Cancel saves nothing; a blank name
  keeps "Unnamed Encounter" (it will ask again next time).
- "⋯" menu on each card: Edit…, Concentrate…, Drop concentration, Remove (after a separator).
  Use reaction / Use legendary action stay visible. Menu themed.

### Tests
296 passing.

### Next
- Before START, no combatant should be marked as current ("ROUND 0 / CURRENT TURN: Pepe").
- Top bar (New/Open/Save) and turn bar, Cinzel + raven logo.
- Participant library (AddParticipantDialog) to add saved PCs and monsters.
- Edition-friendly conditions: free text plus suggested lists (2014 / 2024), exhaustion counter.
- Later, before publishing: choose a license, SRD 5.2 attribution, packaging (PyInstaller).

## 2026-11-19

### Fixed
- Before START no combatant is marked as current; the turn label says "COMBAT NOT STARTED".

### Added
- Card actions in a single row: Use reaction, Use legendary action, "⋯".
- Main window: top bar (raven logo, "Combat Raven" title, New/Open/Save) and turn bar
  (round, current turn, Sort/Add/Start/End turn). Cards keep their natural height.
- Cinzel font bundled in assets/fonts (SIL Open Font License, OFL.txt included) and loaded
  by apply_theme; used for the title, round and current turn.
- Card columns aligned across rows (fixed status width, legendary button keeps its space).
- Participant library (models): templates remember concentration slots and an initiative
  bonus (stored in JSON, old files load with defaults); roll_initiative() = d20 + bonus,
  with an injectable die for tests.

### Decisions
- Library: one list with Ally/Enemy type. Initiative: the app proposes d20 + bonus and the
  DM can override it. Several copies at once, numbered (Goblin 1, Goblin 2…), sharing
  one initiative roll.

### Tests
305 passing.

### Next
- Library: numbered copies, then the UI (library window, "Add from library" with count and
  proposed initiative).
- Edition-friendly conditions: free text plus suggested lists (2014 / 2024), exhaustion counter.
- Later, before publishing: choose a license, SRD 5.2 attribution, packaging (PyInstaller,
  include assets as package data).

## 2026-11-20

### Fixed
- roll_initiative() used `from random import random` and crashed with the real die; a new
  test now covers the default d20 (the injected-die test never ran that path).

### Added
- Numbered copies: ParticipantTemplate.create_combatants(count, initiative, first_number);
  a single first copy keeps its plain name.
- Combat.next_copy_number(base_name) ("Goblin Boss 5" and "Goblinoid 4" don't count;
  a plain "Goblin" counts as 1) and Combat.add_from_template(template, count, initiative)
  for reinforcements that continue the numbering.

### Tests
312 passing.

### Next
- Library UI: "⋯ → Save to library" on the card, "FROM LIBRARY" button with count and
  proposed initiative (rerollable, DM can override), later edit/remove templates.
- Edition-friendly conditions: free text plus suggested lists (2014 / 2024), exhaustion counter.
- Later, before publishing: choose a license, SRD 5.2 attribution, packaging (PyInstaller,
  include assets as package data).

## 2026-11-30

### Added
- ParticipantTemplate.from_combatant(combatant, initiative_bonus): a healthy template
  (max HP, type, legendary actions, concentration slots), new id; current HP and the
  rolled initiative are not copied.
- "⋯ → Save to library" on each card: asks for the initiative bonus and stores the
  template in the library file.
- build_window(data_dir): encounters in data_dir/encounters, library in
  data_dir/participants.json (~/CombatRaven by default).

### Tests
316 passing.

### Next
- "FROM LIBRARY" button: choose a template, count, proposed initiative (d20 + bonus,
  rerollable, DM can override); uses Combat.add_from_template.
- Later: edit/remove templates in the library.
- Edition-friendly conditions: free text plus suggested lists (2014 / 2024), exhaustion counter.
- Later, before publishing: choose a license, SRD 5.2 attribution, packaging (PyInstaller,
  include assets as package data).

## 2026-12-03

### Added
- LibraryDialog ("FROM LIBRARY"): template list, count, proposed initiative (d20 + bonus
  when a template is chosen, ROLL rerolls, the DM can type their own); ADD requires a
  chosen template.
- MainWindow.open_library_dialog + FROM LIBRARY button: adds numbered copies through
  Combat.add_from_template and marks unsaved changes.
- roll_initiative(d20=None) falls back to a real d20, so callers can pass their die through.

### Fixed
- build_window created the library storage twice.

### Tests
323 passing.

### Next
- Edit/remove templates in the library.
- Edition-friendly conditions: free text plus suggested lists (2014 / 2024), exhaustion counter.
- Later, before publishing: choose a license, SRD 5.2 attribution, packaging (PyInstaller,
  include assets as package data).
from dataclasses import dataclass
import random
from uuid import uuid4

from combat_raven.models.combatant import Combatant, CombatantType


@dataclass
class ParticipantTemplate:
    """
    Reusable participant definition.
    """

    name: str
    combatant_type: CombatantType
    max_hp: int
    initiative_bonus: int = 0
    legendary_action_limit: int = 0
    concentration_limit: int = 1
    id: str = None

    def __post_init__(self) -> None:
        if self.id is None:
            self.id = str(uuid4())

    def create_combatant(self, initiative: int) -> Combatant:
        """
        Creates a new combatant instance from this template.
        """
        return Combatant(
            name=self.name,
            initiative=initiative,
            current_hp=self.max_hp,
            max_hp=self.max_hp,
            legendary_action_limit=self.legendary_action_limit,
            concentration_limit=self.concentration_limit,
            combatant_type=self.combatant_type,
        )

    def roll_initiative(self, d20=None) -> int:
        """
        Rolls initiative: a d20 plus this template's initiative bonus.
        """
        if d20 is None:
            d20 = lambda: random.randint(1, 20)
            
        return d20() + self.initiative_bonus

    def create_combatants(self, count: int, initiative: int, first_number: int = 1) -> list[Combatant]:
        """
        Creates numbered copies of this template, all sharing one initiative.
        """
        if count == 1 and first_number == 1:
            return [self.create_combatant(initiative)]

        combatants = []

        for number in range(first_number, count + first_number):
            combatant = self.create_combatant(initiative)
            combatant.name = f"{combatant.name} {number}"
            combatants.append(combatant)

        return combatants

    @classmethod
    def from_combatant(cls, combatant: Combatant, initiative_bonus: int = 0) -> "ParticipantTemplate":
        """
        Creates a template from a combatant already in the combat.
        """
        return cls(
            name=combatant.name,
            combatant_type=combatant.combatant_type,
            max_hp=combatant.max_hp,
            initiative_bonus=initiative_bonus,
            legendary_action_limit=combatant.legendary_action_limit,
            concentration_limit=combatant.concentration_limit,
        )
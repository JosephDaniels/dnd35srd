"""
Print a sample character sheet. No UI, no file I/O.

Run from the project root:
    python utils/smoke_sheet.py
"""

import os
import sys

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from models.dnd35srd_character import Dnd35SRDCharacter


def main():
    character = Dnd35SRDCharacter(
        name="Aria Vex Thornwood",
        first_name="Aria",
        middle_name="Vex",
        last_name="Thornwood",
        full_name="Aria Vex Thornwood",
        aliases=["The Grey Fox"],
        age=27,
        gender="Female",
        pronouns="she/her",
        species="Humanoid",
        hair_colour="black",
        eye_colour="green",
        skin_colour="fair",
        height="5'7\"",
        weight="130 lb",
        build="lean",
        personality="Patient, observant, slow to trust.",
        background="Raised in a caravan, learned to read before she could walk.",
        beliefs="Knowledge is the only thing no one can take from you.",
        history="A former caravan guard who turned to wizardry after a siege.",
        journal=["Day 1: arrived in Shadowdale.", "Day 2: met the wizard."],
        homeland="The Dalelands",
        hometown="Shadowdale",
        affiliations=["The Harpers"],
        titles=["Apprentice of the Silver Tower"],
        inventory=["Spellbook", "Dagger", "Rope (50 ft)"],
        equipment={"main_hand": "Dagger", "armour": "None"},
        languages=["Common", "Elvish", "Draconic"],
        campaign="The Shattered Crown",
        tags=["player-character", "wizard"],
        playable=True,
        is_public=False,
        adoptable=False,
        creator_name="Jordan",
        race="Human",
        alignment="Neutral Good",
        deity="Mystra",
        size="Medium",
        strength=8,
        dexterity=14,
        constitution=12,
        intelligence=18,
        wisdom=13,
        charisma=10,
        experience_points=300,
        hit_points=12,
        maximum_hit_points=12,
        armor_class=12,
        movement_modes={"land": 30, "fly": 0, "swim": 0, "climb": 0, "burrow": 0},
        spellcasting={"wizard": {"spell_slots": {"1": 2}, "prepared": ["Magic Missile"]}},
        conditions=[],
    )

    print(character.get_character_sheet())


if __name__ == "__main__":
    main()
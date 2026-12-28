"""
Additional tests for Dnd35SRDCharacter progression and derived values.

Run from the project root:
    python -m unittest utils.test_dnd35srd_progression -v
"""

import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(_HERE, ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from models.dnd35srd_character import Dnd35SRDCharacter


class TestClassProgression(unittest.TestCase):

    def test_add_class_level_increments_progression(self):
        c = Dnd35SRDCharacter()
        c.add_class_level("Fighter")
        self.assertEqual(c.class_progression.get("fighter"), 1)

    def test_add_class_level_adds_special_abilities(self):
        c = Dnd35SRDCharacter()
        c.add_class_level("Fighter")
        # Level 1 fighter has at least one special ability from the CSV
        self.assertGreater(len(c.special_abilities), 0)

    def test_total_level_sums_all_classes(self):
        c = Dnd35SRDCharacter()
        c.add_class_level("Fighter")
        c.add_class_level("Fighter")
        c.add_class_level("Rogue")
        self.assertEqual(c.total_level(), 3)

    def test_base_attack_bonus_single_class(self):
        c = Dnd35SRDCharacter()
        c.add_class_level("Fighter")  # BAB +1
        self.assertEqual(c.get_base_attack_bonus(), 1)

    def test_base_attack_bonus_multiclass(self):
        c = Dnd35SRDCharacter()
        c.add_class_level("Fighter")  # +1
        c.add_class_level("Fighter")  # +2
        c.add_class_level("Rogue")    # +0
        self.assertEqual(c.get_base_attack_bonus(), 2)

    def test_iterative_attacks(self):
        c = Dnd35SRDCharacter()
        for _ in range(6):
            c.add_class_level("Fighter")
        self.assertEqual(c.get_base_attack_bonus(), 6)
        self.assertEqual(c.get_attack_bonuses(), [6, 1])

    def test_base_save_bonus_single_class(self):
        c = Dnd35SRDCharacter()
        c.add_class_level("Fighter")
        # Fighter 1 has Fort +2, Ref +0, Will +0
        self.assertEqual(c.get_base_save_bonus("fortitude"), 2)
        self.assertEqual(c.get_base_save_bonus("reflex"), 0)
        self.assertEqual(c.get_base_save_bonus("will"), 0)

    def test_total_save_adds_ability_modifier(self):
        c = Dnd35SRDCharacter(constitution=14)
        c.add_class_level("Fighter")
        save = c.get_saving_throw("fortitude")
        self.assertEqual(save["base_bonus"], 2)
        self.assertEqual(save["ability_modifier"], 2)
        self.assertEqual(save["total_bonus"], 4)


class TestSheetWithClassLevels(unittest.TestCase):

    def test_sheet_renders_class_name_and_level(self):
        c = Dnd35SRDCharacter(name="Fighter Test")
        c.add_class_level("Fighter")
        sheet = c.get_character_sheet()
        self.assertIn("Fighter 1", sheet)
        self.assertIn("Total Level", sheet)

    def test_sheet_renders_bab_and_saves(self):
        c = Dnd35SRDCharacter(name="Fighter Test", constitution=14, strength=16)
        c.add_class_level("Fighter")
        sheet = c.get_character_sheet()
        self.assertIn("Base Attack Bonus", sheet)
        self.assertIn("Fortitude", sheet)
        # Fort should be +4 (base 2 + Con 2)
        self.assertIn("+4", sheet)

    def test_sheet_does_not_crash_with_empty_progression(self):
        c = Dnd35SRDCharacter(name="Unclassed")
        sheet = c.get_character_sheet()
        self.assertIn("Unclassed", sheet)


class TestSheetOmission(unittest.TestCase):

    def test_omits_empty_possessions(self):
        c = Dnd35SRDCharacter(name="Empty")
        self.assertNotIn("POSSESSIONS", c.get_character_sheet())

    def test_omits_empty_spellcasting(self):
        c = Dnd35SRDCharacter(name="Noncaster")
        self.assertNotIn("SPELLCASTING", c.get_character_sheet())

    def test_omits_default_status(self):
        c = Dnd35SRDCharacter(name="Healthy")
        self.assertNotIn("STATUS", c.get_character_sheet())


if __name__ == "__main__":
    unittest.main(verbosity=2)
"""
D&D 3.5e SRD character.

Only ruleset-specific state lives here. Anything a character would
have regardless of game system (name, age, appearance, personality,
history, campaign metadata) is owned by the generic Character class
and is neither redefined nor re-initialised in this module.

Class progression tables are read from CSV when needed and cached at
module level. They are never stored on the character.
"""

import csv
import os

from generic_character_sheet import Character
from models.character.dnd35srd.class_progression import ClassProgression
from models.character.dnd35srd.character_skills import CharacterSkills
from models.character.dnd35srd.character_feats import CharacterFeats


# --------------------------------------------------
# PROJECT PATHS
# --------------------------------------------------

def _find_project_root():
    """
    Locate the project root.

    Checks the PROJECT_ROOT environment variable first, then walks up
    from this file looking for a directory containing a "data" folder.
    Replace this with an import from your project config module if one
    already defines PROJECT_ROOT.
    """
    configured = os.environ.get("PROJECT_ROOT")
    if configured:
        return os.path.abspath(configured)

    path = os.path.dirname(os.path.abspath(__file__))
    while True:
        if os.path.isdir(os.path.join(path, "data")):
            return path
        parent = os.path.dirname(path)
        if parent == path:
            return os.getcwd()
        path = parent


PROJECT_ROOT = _find_project_root()

_SAVE_FOLDER = os.path.join(PROJECT_ROOT, "data", "character_sheets")
_PROGRESSION_FOLDER = os.path.join(PROJECT_ROOT, "data", "dnd_classes")

# Parsed class progression tables, keyed by CSV path. Module level so
# nothing character-shaped ever holds a copy of the table.
_PROGRESSION_CACHE = {}


class Dnd35SRDCharacter(Character):

    RULESET = "D&D 3.5e SRD"

    # Fields this class adds on top of Character.CANONICAL_FIELDS.
    RULESET_FIELDS = (
        # Identity
        "race",
        "subrace",
        "alignment",
        "deity",
        "size",
        # Movement
        "movement_modes",
        # Ability scores
        "strength",
        "dexterity",
        "constitution",
        "intelligence",
        "wisdom",
        "charisma",
        # Progression
        "experience_points",
        "special_abilities",
        # Combat
        "hit_points",
        "maximum_hit_points",
        "temporary_hit_points",
        "nonlethal_damage",
        "armor_class",
        "armor_bonus",
        "shield_bonus",
        "natural_armor_bonus",
        "deflection_bonus",
        "miscellaneous_ac_bonus",
        "initiative_bonus",
        "grapple_bonus",
        # Magic
        "spellcasting",
        # Status
        "conditions",
    )

    # Component objects rebuilt on load rather than assigned raw.
    COMPONENT_FIELDS = ("class_progression", "skills", "feats")

    def __init__(self, name="", **kwargs):
        super().__init__(name, **kwargs)

        # CHARACTER DETAILS
        self.race = ""
        self.subrace = ""
        self.alignment = ""
        self.deity = ""
        self.size = "Medium"

        # MOVEMENT
        self.movement_modes = {
            "land": 30,
            "fly": 0,
            "swim": 0,
            "climb": 0,
            "burrow": 0,
        }

        # ABILITY SCORES
        self.strength = 10
        self.dexterity = 10
        self.constitution = 10
        self.intelligence = 10
        self.wisdom = 10
        self.charisma = 10

        # GAME PROGRESSION
        self.class_progression = ClassProgression()
        self.experience_points = 0

        # SKILLS AND FEATS
        self.skills = CharacterSkills()
        self.feats = CharacterFeats()
        self.special_abilities = []

        # COMBAT
        self.hit_points = 0
        self.maximum_hit_points = 0
        self.temporary_hit_points = 0
        self.nonlethal_damage = 0

        self.armor_class = 10
        self.armor_bonus = 0
        self.shield_bonus = 0
        self.natural_armor_bonus = 0
        self.deflection_bonus = 0
        self.miscellaneous_ac_bonus = 0

        self.initiative_bonus = 0
        self.grapple_bonus = 0

        # MAGIC
        self.spellcasting = {}

        # STATUS
        self.conditions = []

    # --------------------------------------------------
    # SPEED
    # --------------------------------------------------

    @property
    def speed(self):
        """Land speed in feet. Single source of truth is movement_modes."""
        return self.movement_modes.get("land", 0)

    # --------------------------------------------------
    # CHARACTER SHEET DISPLAY
    # --------------------------------------------------

    @staticmethod
    def _format_modifier(value):
        """Format a modifier with its sign."""
        return f"{value:+d}"

    def get_character_sheet(self):
        """
        Generate a readable character sheet.

        Generic sections are contributed by Character when it provides
        its own sheet renderer, so this class only renders 3.5 rules.
        """
        sections = []

        if hasattr(Character, "get_character_sheet"):
            sections.append(super().get_character_sheet())

        sections.append(self._ruleset_character_sheet())

        return "\n".join(section for section in sections if section)

    def _ruleset_character_sheet(self):
        """Render the D&D 3.5e specific portion of the character sheet."""

        lines = []

        def section(title):
            lines.append("")
            lines.append("=" * 60)
            lines.append(title.upper())
            lines.append("=" * 60)

        def field(label, value):
            if value is not None and value != "":
                lines.append(f"{label:<24}: {value}")

        # CHARACTER IDENTITY
        section("D&D 3.5e SRD")

        field("Name", self.display_name)
        field("Ruleset", self.RULESET)
        field("Race", self.race)
        field("Subrace", self.subrace)
        field("Class", ", ".join(
            f"{class_name.title()} {level}"
            for class_name, level in self.class_progression.items()
        ) or "Unclassed")
        field("Total Level", self.total_level())
        field("Experience", self.experience_points)
        field("Alignment", self.alignment)
        field("Deity", self.deity)
        field("Size", self.size)

        # ABILITY SCORES
        section("Ability Scores")

        abilities = [
            ("Strength", self.strength),
            ("Dexterity", self.dexterity),
            ("Constitution", self.constitution),
            ("Intelligence", self.intelligence),
            ("Wisdom", self.wisdom),
            ("Charisma", self.charisma),
        ]

        for ability_name, score in abilities:
            modifier = self.get_ability_modifier(score)
            lines.append(
                f"{ability_name:<24}: {score:>3} "
                f"({self._format_modifier(modifier)})"
            )

        # COMBAT
        section("Combat Statistics")

        field("Hit Points", self.hit_points)
        field("Maximum HP", self.maximum_hit_points)
        field("Temporary HP", self.temporary_hit_points)
        field("Nonlethal Damage", self.nonlethal_damage)
        field("Armor Class", self.armor_class)
        field("Armor Bonus", self.armor_bonus)
        field("Shield Bonus", self.shield_bonus)
        field("Natural Armor", self.natural_armor_bonus)
        field("Deflection Bonus", self.deflection_bonus)
        field("Miscellaneous AC", self.miscellaneous_ac_bonus)
        field("Initiative Bonus", self.initiative_bonus)
        field("Grapple Bonus", self.grapple_bonus)
        field("Conditions", ", ".join(self.conditions) or "None")

        # ATTACK
        section("Attack Statistics")

        try:
            field("Base Attack Bonus", self.get_base_attack_bonus())
            field(
                "Attack Bonuses",
                ", ".join(
                    self._format_modifier(value)
                    for value in self.get_attack_bonuses()
                ),
            )
        except (FileNotFoundError, ValueError):
            field("Base Attack Bonus", "Progression unavailable")

        # SAVING THROWS
        section("Saving Throws")

        for save_name in ("fortitude", "reflex", "will"):
            try:
                save = self.get_saving_throw(save_name)
                field(
                    save_name.title(),
                    self._format_modifier(save["total_bonus"]),
                )
            except (FileNotFoundError, ValueError):
                field(save_name.title(), "Progression unavailable")

        # MOVEMENT
        section("Movement")

        field("Speed", f"{self.speed} ft.")

        for mode, distance in self.movement_modes.items():
            if mode != "land" and distance:
                field(mode.title(), f"{distance} ft.")

        # SKILLS
        section("Skills")

        if len(self.skills):

            for skill_name in sorted(self.skills):

                ranks = self.skills.get_ranks(skill_name)
                ability = self.skills.get_ability(skill_name)

                ability_modifier = self.skills.get_ability_modifier(
                    skill_name,
                    self,
                )

                total_modifier = self.skills.get_modifier(
                    skill_name,
                    self,
                )

                ability_name = ability[:3].upper() if ability else "???"

                if isinstance(total_modifier, str):
                    total_text = total_modifier
                elif total_modifier is None:
                    total_text = "Untrained"
                else:
                    total_text = f"{total_modifier:+d}"

                lines.append(
                    f"{skill_name.replace('_', ' ').title():<24}: "
                    f"{ranks:g} ranks, "
                    f"{ability_name} ({ability_modifier:+d}), "
                    f"Total: {total_text}"
                )

        else:
            lines.append("No skills recorded.")

        # FEATS
        section("Feats")

        if len(self.feats):
            for feat in self.feats:
                if isinstance(feat, dict):
                    feat_name = feat.get("name", "Unknown Feat")
                    selection = feat.get("selection")

                    if selection:
                        feat_name += f" ({selection})"

                    lines.append(f"- {feat_name}")
                else:
                    lines.append(f"- {feat}")
        else:
            lines.append("None")

        # SPECIAL ABILITIES
        section("Special Abilities")

        if self.special_abilities:
            for ability in self.special_abilities:
                lines.append(f"- {ability}")
        else:
            lines.append("None")

        # LANGUAGES
        section("Languages")

        lines.append(
            ", ".join(self.languages) if self.languages else "None"
        )

        # POSSESSIONS
        section("Equipment and Inventory")

        if self.equipment:
            for slot, item in self.equipment.items():
                lines.append(f"{slot.replace('_', ' ').title():<24}: {item}")
        else:
            lines.append("Nothing equipped.")

        if self.inventory:
            for item in self.inventory:
                lines.append(f"- {item}")
        else:
            lines.append("Inventory empty")

        lines.append("")
        lines.append("=" * 60)

        return "\n".join(lines)

    def print_character_sheet(self):
        """Print the character sheet to the console."""
        print(self.get_character_sheet())

    def export_character_sheet(self, filepath=None):
        """Export the readable character sheet to a text file."""

        if filepath is None:
            if not self.name:
                raise ValueError(
                    "Character must have a name before exporting."
                )

            filename = self.name.lower().replace(" ", "_") + "_sheet.txt"
            os.makedirs(_SAVE_FOLDER, exist_ok=True)
            filepath = os.path.join(_SAVE_FOLDER, filename)

        with open(filepath, "w", encoding="utf-8") as file:
            file.write(self.get_character_sheet())

        print(f"Exported character sheet to {filepath}")

        return filepath

    # --------------------------------------------------
    # CHARACTER PROGRESSION
    # --------------------------------------------------

    def total_level(self):
        """Return the combined level of all character classes."""
        return self.class_progression.total_level()

    def get_class_level(self, class_name):
        """Return the character's level in a particular class."""
        return self.class_progression.get_level(class_name)

    def get_status(self):
        """Return a short summary of the character."""
        return (
            f"Level {self.total_level()} | "
            f"STR {self.strength}, DEX {self.dexterity}, "
            f"CON {self.constitution}, INT {self.intelligence}, "
            f"WIS {self.wisdom}, CHA {self.charisma}"
        )

    # --------------------------------------------------
    # ABILITY SCORES
    # --------------------------------------------------

    @staticmethod
    def get_ability_modifier(score):
        """Calculate an ability modifier from an ability score."""
        return (score - 10) // 2

    def get_ability_modifiers(self):
        """Return all six ability modifiers."""
        return {
            "strength": self.get_ability_modifier(self.strength),
            "dexterity": self.get_ability_modifier(self.dexterity),
            "constitution": self.get_ability_modifier(self.constitution),
            "intelligence": self.get_ability_modifier(self.intelligence),
            "wisdom": self.get_ability_modifier(self.wisdom),
            "charisma": self.get_ability_modifier(self.charisma),
        }

    # --------------------------------------------------
    # CLASS PROGRESSION TABLES
    # --------------------------------------------------

    @staticmethod
    def _load_progression_table(filepath):
        """
        Load a class progression table from CSV.

        Results are cached at module level, so repeated lookups during a
        single sheet render do not re-read the file. The table is never
        stored on the character.
        """
        cached = _PROGRESSION_CACHE.get(filepath)
        if cached is not None:
            return cached

        if not os.path.exists(filepath):
            raise FileNotFoundError(
                f"Class progression file not found: {filepath}"
            )

        table = []

        with open(filepath, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)

            for row in reader:
                table.append({
                    "level": int(row["level"]),
                    "base_attack_bonus": row["base_attack_bonus"],
                    "fort": int(row["base_fortitude"]),
                    "ref": int(row["base_reflex"]),
                    "will": int(row["base_will"]),
                    "special": [
                        ability.strip()
                        for ability in row["special"].split(",")
                        if ability.strip()
                    ] if row.get("special") else [],
                })

        _PROGRESSION_CACHE[filepath] = table

        return table

    @staticmethod
    def _parse_base_attack_bonus(value):
        """
        Convert a class progression BAB entry into an integer.

        For entries such as '+6/+1', the first value is the character's
        base attack bonus for that class level.
        """
        if not value:
            return 0

        first_attack = str(value).split("/")[0].strip()
        return int(first_attack.replace("+", ""))

    def _get_class_progression_file(self, class_name):
        """Build the expected CSV filepath for a class."""
        filename = (
            "dnd35srd_character_class_progression_"
            f"{class_name.lower().replace(' ', '_')}.csv"
        )

        return os.path.join(_PROGRESSION_FOLDER, filename)

    def _get_level_data(self, class_name):
        """Return the progression row for the character's level in a class."""
        class_level = self.class_progression[class_name]

        table = self._load_progression_table(
            self._get_class_progression_file(class_name)
        )

        if class_level < 1 or class_level > len(table):
            raise ValueError(
                f"Invalid level {class_level} for {class_name}"
            )

        return table[class_level - 1]

    # --------------------------------------------------
    # BASE ATTACK BONUS
    # --------------------------------------------------

    def get_base_attack_bonus(self):
        """Calculate total base attack bonus from all classes."""
        total_bonus = 0

        for class_name in self.class_progression:
            level_data = self._get_level_data(class_name)
            total_bonus += self._parse_base_attack_bonus(
                level_data["base_attack_bonus"]
            )

        return total_bonus

    def get_attack_bonuses(self):
        """
        Return iterative melee or ranged attack bonuses.

        Additional attacks are gained for every full 5 points of base
        attack bonus above +1.
        """
        bab = self.get_base_attack_bonus()

        if bab <= 0:
            return [bab]

        return [
            bab - (5 * index)
            for index in range((bab - 1) // 5 + 1)
        ]

    # --------------------------------------------------
    # SAVING THROWS
    # --------------------------------------------------

    def get_base_save_bonus(self, save_type):
        """
        Calculate base saving throw bonus from all classes.

        Supports multiclass characters.
        """
        save_type = save_type.lower()

        save_columns = {
            "fortitude": "fort",
            "fort": "fort",
            "reflex": "ref",
            "ref": "ref",
            "will": "will",
        }

        if save_type not in save_columns:
            raise ValueError(f"Unknown saving throw: {save_type}")

        column = save_columns[save_type]
        total_bonus = 0

        for class_name in self.class_progression:
            level_data = self._get_level_data(class_name)
            total_bonus += level_data[column]

        return total_bonus

    def get_saving_throw(self, save_type):
        """
        Calculate a complete saving throw bonus:

        Base save from class progression plus the relevant ability
        modifier.
        """
        abilities = {
            "fortitude": "constitution",
            "fort": "constitution",
            "reflex": "dexterity",
            "ref": "dexterity",
            "will": "wisdom",
        }

        normalized = save_type.lower()

        if normalized not in abilities:
            raise ValueError(f"Unknown saving throw: {save_type}")

        ability_name = abilities[normalized]
        ability_score = getattr(self, ability_name)

        base_bonus = self.get_base_save_bonus(normalized)
        ability_modifier = self.get_ability_modifier(ability_score)

        return {
            "save_type": normalized,
            "base_bonus": base_bonus,
            "ability_name": ability_name,
            "ability_score": ability_score,
            "ability_modifier": ability_modifier,
            "total_bonus": base_bonus + ability_modifier,
        }

    # --------------------------------------------------
    # LEVELING UP
    # --------------------------------------------------

    def add_class_level(self, class_name, filepath=None):
        """
        Add one level in a class.

        Special abilities granted by the new level are recorded on the
        character. Progression data itself is not.
        """
        if filepath is None:
            filepath = self._get_class_progression_file(class_name)

        table = self._load_progression_table(filepath)

        current_level = self.class_progression.get(class_name, 0)

        if current_level >= len(table):
            print(
                f"No more levels available in {class_name} progression."
            )
            return

        level_data = table[current_level]

        self.special_abilities.extend([
            ability
            for ability in level_data["special"]
            if ability not in self.special_abilities
        ])

        self.class_progression[class_name] = current_level + 1

        print(
            f"{self.display_name} gained a level in {class_name} "
            f"(now {self.class_progression[class_name]})"
        )

        if level_data["special"]:
            print(f"  Gained: {', '.join(level_data['special'])}")

    # --------------------------------------------------
    # SERIALISATION
    # --------------------------------------------------

    def to_dict(self):
        """Convert the character into JSON-compatible data."""
        data = super().to_dict()

        for name in self.RULESET_FIELDS:
            data[name] = getattr(self, name)

        data["ruleset"] = self.RULESET
        data["class_progression"] = self.class_progression.to_dict()
        data["skills"] = self.skills.to_dict()
        data["feats"] = self.feats.to_dict()

        return data

    @classmethod
    def from_dict(cls, data, *, strict=False):
        """
        Reconstruct a character from saved dictionary data.

        Generic fields are passed to the Character constructor;
        ruleset fields are assigned directly; component objects are
        rebuilt through their own from_dict constructors.
        """
        if not isinstance(data, dict):
            raise TypeError("Character data must be a dictionary.")

        data = dict(data)

        known_fields = (
            set(Character.CANONICAL_FIELDS)
            | set(cls.RULESET_FIELDS)
            | set(cls.COMPONENT_FIELDS)
            | {"ruleset"}
        )

        if strict:
            unknown = set(data) - known_fields
            if unknown:
                raise ValueError(
                    f"Unknown character fields: {', '.join(sorted(unknown))}"
                )

        character = cls(**{
            field: data[field]
            for field in Character.CANONICAL_FIELDS
            if field in data
        })

        for field in cls.RULESET_FIELDS:
            if field in data:
                setattr(character, field, data[field])

        components = {
            "class_progression": ClassProgression.from_dict,
            "skills": CharacterSkills.from_dict,
            "feats": CharacterFeats.from_dict,
        }

        for field, rebuild in components.items():
            if field in data:
                setattr(character, field, rebuild(data[field]))

        return character

    # --------------------------------------------------
    # SAVE AND LOAD
    # --------------------------------------------------

    def save_to_json(self, filepath=None):
        """
        Save the character, defaulting to the character_sheets folder.

        Delegates the write itself to Character.save_to_json, which
        performs an atomic replace and maintains date_modified.
        """
        if filepath is None:
            if not self.name:
                raise ValueError(
                    "Character must have a name before saving."
                )

            filename = self.name.lower().replace(" ", "_") + ".json"
            os.makedirs(_SAVE_FOLDER, exist_ok=True)
            filepath = os.path.join(_SAVE_FOLDER, filename)

        super().save_to_json(filepath)

        print(f"Saved character to {filepath}")

        return filepath

    @classmethod
    def from_json(cls, filename):
        """Load a character sheet and reconstruct its components."""
        return cls.load_from_json(filename)


if __name__ == "__main__":
    print("Dnd35SRDCharacter module loaded successfully.")
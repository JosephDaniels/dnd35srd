"""
Character Editor.

Standalone editor for a saved Dnd35SRDCharacter JSON file.

Run from the project root:
    python utils/character_editor/character_editor_window.py
"""

import os
import sys
import tkinter as tk
from tkinter import messagebox, ttk

_HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(_HERE, "..", ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from models.dnd35srd_character import Dnd35SRDCharacter


class CharacterEditorWindow(tk.Toplevel):

    def __init__(self, master, character):
        super().__init__(master)
        self.character = character
        self.fields = {}
        self.attributes = {}

        self.title(f"Editing {getattr(character, 'name', 'Character')}")
        self.geometry("850x700")
        self.minsize(700, 550)

        self.create_interface()

    def get_value(self, attribute, default=""):
        value = getattr(self.character, attribute, default)
        return default if value is None else value

    def create_string_field(self, label, value):
        if isinstance(value, (list, tuple)):
            value = ", ".join(str(item) for item in value)
        variable = tk.StringVar(value=str(value))
        self.fields[label] = variable
        return variable

    def add_fields_to(self, tab, field_names):
        for row, (label, attribute) in enumerate(field_names):
            value = self.get_value(attribute)
            variable = self.create_string_field(label, value)
            ttk.Label(tab, text=label).grid(row=row, column=0, sticky="e", padx=8, pady=4)
            ttk.Entry(tab, textvariable=variable, width=40).grid(
                row=row, column=1, sticky="w", padx=8, pady=4
            )

    def create_interface(self):
        notebook = ttk.Notebook(self)
        notebook.pack(expand=True, fill="both", padx=10, pady=10)

        tabs = {
            "Identity": self.create_identity_tab,
            "Attributes": self.create_attributes_tab,
            "Backstory": self.create_backstory_tab,
            "Game & Metadata": self.create_metadata_tab,
        }
        for title, builder in tabs.items():
            frame = ttk.Frame(notebook)
            notebook.add(frame, text=title)
            builder(frame)

        buttons = ttk.Frame(self)
        buttons.pack(pady=10)
        ttk.Button(buttons, text="Save", command=self.save_character).pack(side=tk.LEFT, padx=5)
        ttk.Button(buttons, text="Exit Without Saving", command=self.destroy).pack(side=tk.LEFT, padx=5)

    def create_identity_tab(self, tab):
        fields = [
            ("Name", "name"), ("Race", "race"), ("Age", "age"),
            ("Gender", "gender"), ("Eye Colour", "eye_colour"),
            ("Hair Colour", "hair_colour"), ("Skin Colour", "skin_colour"),
            ("Height", "height"), ("Weight", "weight"), ("Build", "build"),
            ("Alignment", "alignment"), ("Background", "background"),
        ]
        self.add_fields_to(tab, fields)

        row = len(fields)
        ttk.Label(tab, text="Character Class").grid(row=row, column=0, sticky="e", padx=8, pady=4)
        progression = getattr(self.character, "class_progression", None)
        levels = getattr(progression, "levels", {}) if progression is not None else {}
        class_display = ", ".join(f"{name} {level}" for name, level in levels.items())
        self.create_string_field("Class", class_display)
        ttk.Entry(tab, textvariable=self.fields["Class"], width=40).grid(
            row=row, column=1, sticky="w", padx=8, pady=4
        )

    def create_attributes_tab(self, tab):
        ttk.Label(tab, text="Character Attributes", font=("Arial", 11, "bold")).grid(
            row=0, column=0, columnspan=2, pady=10
        )
        row = 1
        for attribute in ("strength", "dexterity", "constitution",
                          "intelligence", "wisdom", "charisma"):
            if not hasattr(self.character, attribute):
                continue
            value = getattr(self.character, attribute)
            if not isinstance(value, (int, float)):
                continue
            variable = tk.IntVar(value=int(value))
            ttk.Label(tab, text=attribute.capitalize()).grid(row=row, column=0, sticky="e", padx=8, pady=4)
            tk.Spinbox(tab, from_=0, to=1000, width=8, textvariable=variable).grid(
                row=row, column=1, sticky="w", padx=8, pady=4
            )
            self.attributes[attribute] = variable
            row += 1

    def create_backstory_tab(self, tab):
        fields = [
            ("Personality", "personality"), ("Beliefs", "beliefs"),
            ("History", "history"), ("Notes", "notes"),
            ("Homeland", "homeland"), ("Hometown", "hometown"),
            ("Deity", "deity"), ("Languages", "languages"),
            ("Notable Marks", "notable_marks"), ("Description", "description"),
        ]
        self.add_fields_to(tab, fields)

    def create_metadata_tab(self, tab):
        metadata_options = [
            ("Campaign", "campaign"),
            ("Creator Name", "creator_name"),
            ("Discord Username", "discord_username"),
        ]
        for row, (label, attribute) in enumerate(metadata_options):
            value = getattr(self.character, attribute, "")
            variable = tk.StringVar(value=str(value or ""))
            ttk.Label(tab, text=label).grid(row=row, column=0, sticky="e", padx=8, pady=5)
            ttk.Entry(tab, textvariable=variable, width=38).grid(
                row=row, column=1, sticky="w", padx=8, pady=5
            )
            self.fields[label] = variable

        character_id = getattr(self.character, "character_id", "Unavailable")
        ttk.Label(tab, text="Character ID").grid(row=5, column=0, sticky="e", padx=8, pady=5)
        ttk.Label(tab, text=str(character_id)).grid(row=5, column=1, sticky="w", padx=8, pady=5)

    def save_character(self):
        try:
            name = self.fields["Name"].get().strip()
            if not name:
                raise ValueError("Character name cannot be empty.")
            self.character.name = name

            direct_fields = {
                "Race": "race", "Gender": "gender",
                "Eye Colour": "eye_colour", "Hair Colour": "hair_colour",
                "Skin Colour": "skin_colour", "Height": "height",
                "Weight": "weight", "Build": "build",
                "Alignment": "alignment", "Background": "background",
                "Homeland": "homeland", "Hometown": "hometown",
                "Deity": "deity", "Notable Marks": "notable_marks",
                "Description": "description", "Personality": "personality",
                "Beliefs": "beliefs", "History": "history",
                "Notes": "notes", "Campaign": "campaign",
                "Creator Name": "creator_name",
                "Discord Username": "discord_username",
            }
            for label, attribute in direct_fields.items():
                if label in self.fields:
                    setattr(self.character, attribute, self.fields[label].get().strip())

            age_text = self.fields["Age"].get().strip()
            if age_text:
                if not age_text.isdigit():
                    raise ValueError("Age must be a non-negative whole number.")
                self.character.age = int(age_text)
            else:
                self.character.age = None

            if "Languages" in self.fields:
                self.character.languages = [
                    item.strip()
                    for item in self.fields["Languages"].get().split(",")
                    if item.strip()
                ]

            for attribute, variable in self.attributes.items():
                setattr(self.character, attribute, int(variable.get()))

            class_text = self.fields["Class"].get().strip()
            progression = getattr(self.character, "class_progression", None)
            if progression is not None and hasattr(progression, "levels"):
                new_classes = {}
                for entry in class_text.split(","):
                    entry = entry.strip()
                    if not entry:
                        continue
                    parts = entry.rsplit(" ", 1)
                    if len(parts) != 2 or not parts[1].isdigit():
                        raise ValueError("Classes must use the format: Fighter 2, Wizard 1")
                    new_classes[parts[0].lower()] = int(parts[1])
                progression.levels = new_classes

            saved_path = self.character.save_to_json()
            messagebox.showinfo(
                "Success",
                f"{self.character.name} saved successfully.\n\n{saved_path}",
            )
            self.destroy()

        except Exception as error:
            messagebox.showerror("Save Error", f"Failed to save character:\n\n{error}")


# ----------------------------------
# ENTRY POINT
# ----------------------------------

def main():
    from utils.character_editor.character_selection_window import (
        CharacterSelectionWindow,
    )
    root = tk.Tk()
    root.withdraw()
    character_directory = os.path.join(PROJECT_ROOT, "data", "character_sheets")
    CharacterSelectionWindow(root, character_directory)
    root.mainloop()


if __name__ == "__main__":
    main()
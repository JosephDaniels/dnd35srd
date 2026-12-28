import os
import sys
import tkinter as tk
from tkinter import ttk, messagebox

# root/utils/character_creator/ui/class_race_gender_window.py
#  -> dirname = .../ui
#  -> ../../.. = root
_HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(_HERE, "..", "..", ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from models.dnd35srd_character import Dnd35SRDCharacter

try:
    from models.races import ALL_CHARACTER_RACES
except ImportError:
    ALL_CHARACTER_RACES = ["Human", "Elf", "Dwarf", "Halfling", "Gnome"]

# No try/except — fail loudly if the next window can't be imported.
from utils.character_creator.ui.roll_or_pointbuy import Roll_or_Point_Buy_Prompt

_CLASS_DATA_DIR = os.path.join(PROJECT_ROOT, "data", "dnd_classes")
_CLASS_PREFIX = "dnd35srd_character_class_progression_"


def split_full_name(full_name):
    parts = full_name.strip().split()
    if len(parts) == 1:
        return {"first_name": parts[0], "middle_name": "", "last_name": ""}
    if len(parts) == 2:
        return {"first_name": parts[0], "middle_name": "", "last_name": parts[1]}
    return {
        "first_name": parts[0],
        "middle_name": " ".join(parts[1:-1]),
        "last_name": parts[-1],
    }


def available_class_names():
    names = []
    if os.path.isdir(_CLASS_DATA_DIR):
        for fname in os.listdir(_CLASS_DATA_DIR):
            if fname.endswith(".csv") and fname.startswith(_CLASS_PREFIX):
                raw = fname[len(_CLASS_PREFIX):-len(".csv")]
                names.append(raw.replace("_", " ").title())
    return sorted(names)


class ClassRaceGenderWindow(tk.Toplevel):
    def __init__(self, master, full_name):
        super().__init__(master)
        self.master = master
        self.full_name = full_name
        self.title("Choose Class, Race, and Gender")
        self.geometry("450x300")
        self.configure(bg="#1e1e1e")

        self.class_var = tk.StringVar()
        self.race_var = tk.StringVar()
        self.gender_var = tk.StringVar()

        classes = available_class_names()
        if not classes:
            messagebox.showerror(
                "No classes",
                f"No class progression CSVs were found in:\n{_CLASS_DATA_DIR}",
            )

        tk.Label(self, text="Class", bg="#1e1e1e", fg="white").pack(pady=(10, 0))
        self.class_combo = ttk.Combobox(
            self, textvariable=self.class_var, values=classes, state="readonly"
        )
        if classes:
            self.class_combo.current(0)
        self.class_combo.pack()

        tk.Label(self, text="Race", bg="#1e1e1e", fg="white").pack(pady=(10, 0))
        races = sorted({r.title() for r in ALL_CHARACTER_RACES}) or ["Human"]
        self.race_combo = ttk.Combobox(
            self, textvariable=self.race_var, values=races, state="readonly", width=30
        )
        self.race_combo.current(0)
        self.race_combo.pack()

        tk.Label(self, text="Gender", bg="#1e1e1e", fg="white").pack(pady=(10, 0))
        self.gender_combo = ttk.Combobox(
            self,
            textvariable=self.gender_var,
            values=["Male", "Female", "Nonbinary", "Agender",
                    "Transgender Female", "Transgender Male"],
            state="readonly",
        )
        self.gender_combo.current(0)
        self.gender_combo.pack()

        tk.Button(self, text="Continue", command=self.finish).pack(pady=20)

    def finish(self):
        class_name = self.class_var.get().strip()
        race = self.race_var.get().strip()
        gender = self.gender_var.get().strip()

        if not class_name:
            messagebox.showerror("Error", "Please choose a class.")
            return

        parts = split_full_name(self.full_name)
        char = Dnd35SRDCharacter(name=self.full_name)
        char.first_name = parts["first_name"]
        char.middle_name = parts["middle_name"]
        char.last_name = parts["last_name"]
        char.full_name = self.full_name
        char.race = race
        char.gender = gender

        try:
            char.add_class_level(class_name)
        except FileNotFoundError as exc:
            messagebox.showerror(
                "Error",
                f"Could not load class progression:\n{exc}",
            )
            return

        self.destroy()
        Roll_or_Point_Buy_Prompt(self.master, char)
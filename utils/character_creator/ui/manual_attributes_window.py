import sys
import os
import tkinter as tk
from tkinter import messagebox

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../')))

from utils.character_creator.ui.appearance_window import AppearanceWindow


class Manual_Attributes_Window(tk.Toplevel):
    STATS = [
        ("Strength", "strength"),
        ("Dexterity", "dexterity"),
        ("Constitution", "constitution"),
        ("Intelligence", "intelligence"),
        ("Wisdom", "wisdom"),
        ("Charisma", "charisma"),
    ]

    def __init__(self, master, character):
        super().__init__(master)
        self.master = master
        self.character = character
        self.title("Manual Attribute Entry")
        self.geometry("400x350")
        self.configure(bg="#1e1e1e")

        tk.Label(
            self,
            text="Enter each ability score (1-30):",
            font=("Helvetica", 12),
            bg="#1e1e1e",
            fg="white",
        ).pack(pady=10)

        self.entries = {}

        form = tk.Frame(self, bg="#1e1e1e")
        form.pack(pady=10)

        for label, attr in self.STATS:
            row = tk.Frame(form, bg="#1e1e1e")
            row.pack(pady=3)

            tk.Label(
                row, text=label + ":", width=12, anchor="w",
                bg="#1e1e1e", fg="white",
            ).pack(side=tk.LEFT)

            entry = tk.Entry(row, width=6)
            entry.insert(0, str(getattr(character, attr, 10)))
            entry.pack(side=tk.LEFT, padx=4)

            self.entries[attr] = entry

        tk.Button(self, text="Confirm", command=self.confirm).pack(pady=20)

    def confirm(self):
        values = {}

        for attr, entry in self.entries.items():
            raw = entry.get().strip()
            try:
                score = int(raw)
            except ValueError:
                messagebox.showerror("Invalid", f"'{raw}' is not a whole number.")
                return

            if not 1 <= score <= 30:
                messagebox.showerror(
                    "Out of range",
                    f"{attr.title()} must be between 1 and 30.",
                )
                return

            values[attr] = score

        for attr, score in values.items():
            setattr(self.character, attr, score)

        self.destroy()
        AppearanceWindow(self.master, self.character)
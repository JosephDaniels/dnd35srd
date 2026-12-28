import os
import sys
import tkinter as tk

_HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(_HERE, "..", "..", ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

try:
    from flaws import Flaws
    FLAW_OPTIONS = [name for name, _ in Flaws.FLAWS]
except Exception:
    FLAW_OPTIONS = [
        "Arrogant", "Jealous", "Spoiled", "Stubborn", "Anxiety",
        "Cruel", "Greedy", "Deceitful", "Cowardly", "Wrathful",
        "Addicted", "Obsessive", "Naive", "Lustful", "Bloodthirsty",
        "Lonely", "Gluttonous", "Lazy", "Humorless",
    ]

PERSONALITY_TRAITS = [
    "I judge people by their actions, not their words.",
    "I'm always polite and respectful.",
    "I'm haunted by memories of war.",
    "I'm full of witty quips and a love of wordplay.",
    "I'm driven by a wanderlust to see the world.",
    "I'm always the first to step into danger.",
]

IDEAL_OPTIONS = [
    "Justice", "Honour", "Freedom", "Knowledge", "Power", "Faith",
    "Balance", "Charity", "Creativity", "Destiny", "Glory", "Nation",
    "Redemption", "Self-Discovery", "Tolerance", "Tradition",
]

BOND_OPTIONS = [
    "My family is everything.",
    "An old debt I must repay.",
    "I owe my life to a mentor.",
    "A lost love I still seek.",
    "My homeland needs defending.",
    "A sacred relic I must protect.",
    "A rival I must prove myself against.",
]

BACKGROUND_OPTIONS = [
    "Acolyte", "Charlatan", "Criminal", "Entertainer", "Folk Hero",
    "Guild Artisan", "Hermit", "Noble", "Outlander", "Sage",
    "Sailor", "Soldier", "Urchin",
]

class IdealsWindow(tk.Toplevel):
    def __init__(self, master, character):
        super().__init__(master)
        self.master = master
        self.character = character
        self.title("Personality & Ideals")
        self.geometry("600x700")
        self.configure(bg="#1e1e1e")

        self.fields = {
            "Personality Traits": [tk.StringVar() for _ in range(3)],
            "Ideals": tk.StringVar(value=getattr(character, "beliefs", "")),
            "Bonds": tk.StringVar(value=""),
            "Flaws": tk.StringVar(value=""),
            "Background": tk.StringVar(value=getattr(character, "background", "")),
            "Alignment": tk.StringVar(value=getattr(character, "alignment", "")),
            "Faith": tk.StringVar(value=getattr(character, "deity", "")),
            "Homeland": tk.StringVar(value=getattr(character, "homeland", "")),
        }

        for label_text, var in self.fields.items():
            frame = tk.Frame(self, bg="#1e1e1e")
            frame.pack(pady=4, padx=10, fill=tk.X)
            tk.Label(
                frame, text=label_text, width=20, anchor="w",
                bg="#1e1e1e", fg="white",
            ).pack(side=tk.LEFT)

            if label_text == "Personality Traits":
                for trait_var in var:
                    dropdown = tk.OptionMenu(frame, trait_var, *PERSONALITY_TRAITS)
                    dropdown.config(width=15)
                    dropdown.pack(side=tk.LEFT, padx=2)
            elif label_text == "Ideals":
                tk.OptionMenu(frame, var, *IDEAL_OPTIONS).pack(side=tk.LEFT)
            elif label_text == "Bonds":
                tk.OptionMenu(frame, var, *BOND_OPTIONS).pack(side=tk.LEFT)
            elif label_text == "Flaws":
                tk.OptionMenu(frame, var, *FLAW_OPTIONS).pack(side=tk.LEFT)
            elif label_text == "Background":
                tk.OptionMenu(frame, var, *BACKGROUND_OPTIONS).pack(side=tk.LEFT)
            else:
                tk.Entry(frame, textvariable=var, width=45).pack(side=tk.LEFT)

        tk.Button(self, text="Finish Character", command=self.finish).pack(pady=20)

    def finish(self):
        traits = ", ".join(
            v.get() for v in self.fields["Personality Traits"] if v.get()
        )
        self.character.personality = traits
        self.character.beliefs = self.fields["Ideals"].get()
        self.character.background = self.fields["Background"].get()
        self.character.alignment = self.fields["Alignment"].get()
        self.character.deity = self.fields["Faith"].get()
        self.character.homeland = self.fields["Homeland"].get()

        extra = []
        bonds = self.fields["Bonds"].get()
        flaws = self.fields["Flaws"].get()
        if bonds:
            extra.append(f"Bonds: {bonds}")
        if flaws:
            extra.append(f"Flaws: {flaws}")
        if extra:
            self.character.notes = "\n".join(extra)

        self.destroy()

        saved = self.character.save_to_json()
        from tkinter import messagebox
        messagebox.showinfo("Saved", f"Character saved to:\n{saved}")
        self.master.destroy()
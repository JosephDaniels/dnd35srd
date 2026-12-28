import tkinter as tk

from utils.character_creator.ui.ideals_window import IdealsWindow


class AppearanceWindow(tk.Toplevel):
    FIELDS = {
        "Eye Colour": "eye_colour",
        "Hair Colour": "hair_colour",
        "Skin Colour": "skin_colour",
        "Height": "height",
        "Weight": "weight",
        "Build": "build",
        "Notable Marks": "notable_marks",
        "Description": "description",
    }

    DROPDOWN_OPTIONS = {
        "Eye Colour": [
            "Blue", "Green", "Hazel", "Brown", "Black", "Gray", "Amber",
            "Red", "Violet", "Yellow", "Gold", "Silver", "White", "Pink",
            "Heterochromia", "Glowing", "Multicolour",
        ],
        "Hair Colour": [
            "Black", "Brown", "Blonde", "Red", "Gray", "White", "Bald",
            "Auburn", "Silver", "Blue", "Green", "Pink", "Purple", "Orange",
            "Streaked", "Glowing", "Multicolour",
        ],
        "Skin Colour": [
            "Pale", "Fair", "Tan", "Olive", "Brown", "Dark", "Ebony",
            "Albino", "Gray", "Green", "Blue", "Purple", "Red", "Scaled",
            "Furred", "Metallic", "Translucent",
        ],
        "Build": [
            "Slim", "Average", "Muscular", "Stocky", "Curvy", "Lean",
            "Petite", "Lanky", "Heavyset", "Broad", "Athletic", "Gaunt",
            "Bulky", "Amorphous", "Otherworldly",
        ],
    }

    def __init__(self, master, character):
        super().__init__(master)
        self.master = master
        self.character = character
        self.title("Appearance")
        self.geometry("500x600")
        self.configure(bg="#1e1e1e")

        self.field_vars = {}

        for label_text, attr in self.FIELDS.items():
            current = getattr(character, attr, "") or ""
            var = tk.StringVar(value=str(current))
            self.field_vars[label_text] = var

            frame = tk.Frame(self, bg="#1e1e1e")
            frame.pack(pady=4, padx=10, fill=tk.X)

            tk.Label(
                frame, text=label_text, width=18, anchor="w",
                bg="#1e1e1e", fg="white",
            ).pack(side=tk.LEFT)

            if label_text in self.DROPDOWN_OPTIONS:
                dropdown = tk.OptionMenu(frame, var, *self.DROPDOWN_OPTIONS[label_text])
                dropdown.config(width=37)
                dropdown.pack(side=tk.LEFT)
            else:
                tk.Entry(frame, textvariable=var, width=40).pack(side=tk.LEFT)

        tk.Button(
            self, text="Continue to Ideals", command=self.finish
        ).pack(pady=20)

    def finish(self):
        for label_text, attr in self.FIELDS.items():
            setattr(self.character, attr, self.field_vars[label_text].get())

        self.destroy()
        IdealsWindow(self.master, self.character)
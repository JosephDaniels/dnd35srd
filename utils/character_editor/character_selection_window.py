import json
import math
import tkinter as tk
from pathlib import Path
from tkinter import ttk, messagebox

from utils.character_editor.character_editor_window import CharacterEditorWindow
from models.dnd35srd_character import Dnd35SRDCharacter


class CharacterSelectionWindow(tk.Toplevel):

    CHARACTERS_PER_PAGE = 10

    def __init__(self, master, character_directory):
        super().__init__(master)
        self.master = master
        self.character_directory = Path(character_directory)

        self.title("Select Character")
        self.geometry("750x500")
        self.configure(bg="#1e1e1e")

        self.characters = []
        self.current_page = 0

        self.create_widgets()
        self.load_character_list()

    def create_widgets(self):
        tk.Label(
            self, text="Select a Character", font=("Helvetica", 18, "bold"),
            bg="#1e1e1e", fg="white",
        ).pack(pady=15)

        self.table_frame = tk.Frame(self, bg="#1e1e1e")
        self.table_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        columns = ("name", "race", "class", "level", "ruleset")
        self.character_table = ttk.Treeview(
            self.table_frame, columns=columns, show="headings", height=10
        )

        for col, text, width in (
            ("name", "Name", 180),
            ("race", "Race", 100),
            ("class", "Class", 130),
            ("level", "Level", 60),
            ("ruleset", "Ruleset", 150),
        ):
            self.character_table.heading(col, text=text)
            self.character_table.column(col, width=width,
                                        anchor="center" if col == "level" else "w")

        scrollbar = ttk.Scrollbar(
            self.table_frame, orient=tk.VERTICAL,
            command=self.character_table.yview,
        )
        self.character_table.configure(yscrollcommand=scrollbar.set)
        self.character_table.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.character_table.bind(
            "<Double-1>", lambda event: self.load_selected_character()
        )
        self.character_table.bind(
            "<<TreeviewSelect>>", self.on_character_selected
        )

        self.page_label = tk.Label(
            self, text="Page 1 of 1", font=("Helvetica", 10),
            bg="#1e1e1e", fg="white",
        )
        self.page_label.pack(pady=5)

        nav = tk.Frame(self, bg="#1e1e1e")
        nav.pack(pady=10)
        self.previous_button = tk.Button(nav, text="Previous", command=self.previous_page, width=12)
        self.previous_button.pack(side=tk.LEFT, padx=5)
        self.next_button = tk.Button(nav, text="Next", command=self.next_page, width=12)
        self.next_button.pack(side=tk.LEFT, padx=5)

        buttons = tk.Frame(self, bg="#1e1e1e")
        buttons.pack(pady=10)
        self.load_button = tk.Button(
            buttons, text="Load Character", command=self.load_selected_character,
            width=18, state=tk.DISABLED,
        )
        self.load_button.pack(side=tk.LEFT, padx=5)
        self.delete_button = tk.Button(
            buttons, text="Delete Character", command=self.delete_selected_character,
            width=18, state=tk.DISABLED, fg="white", bg="#8b2222",
            activebackground="#aa3333",
        )
        self.delete_button.pack(side=tk.LEFT, padx=5)
        tk.Button(buttons, text="Cancel", command=self.destroy, width=12).pack(side=tk.LEFT, padx=5)

    def load_character_list(self):
        self.characters = []
        self.character_directory.mkdir(parents=True, exist_ok=True)
        json_files = list(self.character_directory.glob("*.json"))

        for file_path in json_files:
            try:
                with file_path.open("r", encoding="utf-8") as file:
                    data = json.load(file)

                progression = data.get("class_progression", {})
                if isinstance(progression, dict):
                    class_names = [name.title() for name, level in progression.items()
                                   if isinstance(level, int) and level > 0]
                    total_level = sum(level for level in progression.values()
                                      if isinstance(level, int) and level > 0)
                else:
                    class_names = []
                    total_level = 0

                self.characters.append({
                    "path": file_path,
                    "name": data.get("name", file_path.stem),
                    "race": data.get("race") or "N/A",
                    "class": ", ".join(class_names) if class_names else "Generic",
                    "level": total_level if total_level else "N/A",
                    "ruleset": data.get("ruleset") or "Unknown",
                })
            except (json.JSONDecodeError, OSError, AttributeError) as error:
                print(f"Could not read {file_path.name}: {error}")

        self.characters.sort(key=lambda character: character["name"].lower())
        self.current_page = 0
        self.display_page()

    def display_page(self):
        self.character_table.delete(*self.character_table.get_children())
        start = self.current_page * self.CHARACTERS_PER_PAGE
        end = start + self.CHARACTERS_PER_PAGE
        for index, character in enumerate(self.characters[start:end], start=start):
            self.character_table.insert(
                "", tk.END, iid=str(index),
                values=(
                    character["name"], character["race"], character["class"],
                    character["level"], character["ruleset"],
                ),
            )

        total = len(self.characters)
        total_pages = max(1, math.ceil(total / self.CHARACTERS_PER_PAGE))
        self.page_label.config(
            text=f"Page {self.current_page + 1} of {total_pages} ({total} characters)"
        )
        self.previous_button.config(
            state=tk.NORMAL if self.current_page > 0 else tk.DISABLED
        )
        self.next_button.config(
            state=tk.NORMAL if self.current_page < total_pages - 1 else tk.DISABLED
        )
        self.load_button.config(state=tk.DISABLED)
        self.delete_button.config(state=tk.DISABLED)

    def previous_page(self):
        if self.current_page > 0:
            self.current_page -= 1
            self.display_page()

    def next_page(self):
        total_pages = max(1, math.ceil(len(self.characters) / self.CHARACTERS_PER_PAGE))
        if self.current_page < total_pages - 1:
            self.current_page += 1
            self.display_page()

    def on_character_selected(self, event=None):
        has_selection = bool(self.character_table.selection())
        self.load_button.config(state=tk.NORMAL if has_selection else tk.DISABLED)
        self.delete_button.config(state=tk.NORMAL if has_selection else tk.DISABLED)

    def delete_selected_character(self):
        selection = self.character_table.selection()
        if not selection:
            return
        index = int(selection[0])
        character_data = self.characters[index]
        file_path = Path(character_data["path"])

        confirmed = messagebox.askyesno(
            "Delete Character",
            f"Are you sure you want to permanently delete {character_data['name']}?\n\n"
            "This action cannot be undone.",
            icon="warning",
        )
        if not confirmed:
            return

        try:
            file_path.unlink()
            messagebox.showinfo("Character Deleted", f"{character_data['name']} has been deleted.")
            self.load_character_list()
        except OSError as error:
            messagebox.showerror("Deletion Failed", f"Could not delete:\n\n{error}")

    def load_selected_character(self):
        selection = self.character_table.selection()
        if not selection:
            return

        index = int(selection[0])
        file_path = self.characters[index]["path"]

        try:
            character = Dnd35SRDCharacter.load_from_json(str(file_path))
            CharacterEditorWindow(self.master, character)
            self.destroy()
        except Exception as error:
            messagebox.showerror(
                "Loading Error",
                f"Could not load this character:\n\n{error}",
            )
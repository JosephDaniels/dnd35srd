# test_dnd35srd.py — run from repo root
import os
import tempfile

from dnd35srd_character import Dnd35SRDCharacter

def main():
    c = Dnd35SRDCharacter(
        name="Shadow",
        first_name="Jonathan",
        middle_name="Michael",
        last_name="Smith",
    )
    c.full_name = "Jonathan Michael Smith"
    c.race = "Half-Elf"
    c.alignment = "Chaotic Good"
    c.strength = 16
    c.dexterity = 14
    c.class_progression["fighter"] = 3

    # 1. Canonical filename
    stem = c.filename_stem
    print("filename_stem:", stem)
    assert stem == f"Jonathan_Michael_Smith_{c.character_id[:8]}"
    assert c.default_filename == stem + ".json"

    # 2. save_to_json() with no args → canonical name in cwd/character_sheets
    path = c.save_to_json()
    print("saved:", path)
    assert os.path.basename(path) == c.default_filename
    assert os.path.exists(path)

    # 3. Round trip
    loaded = Dnd35SRDCharacter.load_from_json(path)
    assert loaded.character_id == c.character_id
    assert loaded.first_name == "Jonathan"
    assert loaded.race == "Half-Elf"
    assert loaded.strength == 16
    assert loaded.class_progression.get("fighter") == 3

    # 4. to_dict doesn't alias live state
    d = c.to_dict()
    d["special_abilities"].append("MUTATED")
    d["movement_modes"]["land"] = 999
    assert "MUTATED" not in c.special_abilities
    assert c.movement_modes["land"] == 30

    # 5. Sheet renders (generic section + ruleset section)
    sheet = c.get_character_sheet()
    assert "IDENTITY" in sheet and "Preferred Name" in sheet
    assert "D&D 3.5E SRD" in sheet
    assert "Shadow" in sheet
    print("\n--- SHEET (first 80 lines) ---")
    print("\n".join(sheet.splitlines()[:80]))

    # 6. TXT export uses canonical stem
    txt = c.export_character_sheet()
    print("exported:", txt)
    assert os.path.basename(txt) == f"{stem}_sheet.txt"

    # 7. Collision guard: 8-hex prefix collision
    with tempfile.TemporaryDirectory() as tmp:
        a = Dnd35SRDCharacter(name="A", first_name="Same", last_name="Name")
        b = Dnd35SRDCharacter(name="B", first_name="Same", last_name="Name")
        b.character_id = a.character_id[:8] + "0000-0000-0000-000000000000"
        pa = a.save_to_json(directory=tmp)
        pb = b.save_to_json(directory=tmp)
        print("collision a:", os.path.basename(pa))
        print("collision b:", os.path.basename(pb))
        assert pa != pb
        assert os.path.exists(pa) and os.path.exists(pb)

    print("\nAll checks passed.")

if __name__ == "__main__":
    main()
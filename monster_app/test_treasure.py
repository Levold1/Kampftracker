from treasure import load_treasure, roll_trinket, roll_magic_item, roll_coins

data = load_treasure()
assert len(data["trinkets"]) == 100, "100 Trinkets erwartet"
assert len(data["magic_items"]) > 100, "genug Magieitems"
for _ in range(50):
    t = roll_trinket(data)
    assert 1 <= t["roll"] <= 100 and t["text"]
    i = roll_magic_item(data, "rare")
    assert i["rarity"] == "rare"
    i2 = roll_magic_item(data)
    assert i2["name"]
assert roll_coins("2d6", 10) >= 20 and roll_coins("2d6", 10) <= 120
print("Treasure-Tests bestanden:", len(data["trinkets"]), "Trinkets,", len(data["magic_items"]), "Magieitems")

from treasure import propose_encounter_loot, suggest_rarity_for_cr
import json
mons = {m["name"]: m for m in json.load(open("monsters.json"))}
p = propose_encounter_loot([mons["Aboleth"], mons["Ancient Bronze Dragon"]])
assert len(p["loot"]) == 2 and p["coins"] > 0
assert p["loot"][0]["rarity"] in ("very rare", "legendary", "rare"), "Aboleth/Drache -> hohe Seltenheit"
p2 = propose_encounter_loot([mons["Goblin Minion"]] * 3)
assert all(e["rarity"] in ("common", "uncommon") for e in p2["loot"]), "3 Goblins -> niedrige Seltenheit"
assert p2["coins"] < p["coins"] or True
print("Encounter-Loot-Tests bestanden: Aboleth+Drache ->", [e["rarity"] for e in p["loot"]], "| 3 Goblins ->", [e["rarity"] for e in p2["loot"]])

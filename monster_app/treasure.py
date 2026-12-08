"""Schatzgenerator auf SRD-Basis (Daten aus treasure.json)."""
import json
import os
import random

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

RARITY_WEIGHTS = {"common": 50, "uncommon": 30, "rare": 15, "very rare": 4, "legendary": 1}


def load_treasure():
    with open(os.path.join(BASE_DIR, "treasure.json"), encoding="utf-8") as f:
        return json.load(f)


def roll_trinket(data):
    roll = random.randint(1, 100)
    entry = next((t for t in data["trinkets"] if int(t["roll"]) == roll), None)
    return {"roll": roll, "text": entry["text"] if entry else "?"}


def roll_magic_item(data, rarity=None):
    items = data["magic_items"]
    if rarity and rarity != "zufällig":
        pool = [i for i in items if i["rarity"] == rarity]
        if pool:
            return random.choice(pool)
    weights = [RARITY_WEIGHTS.get(i["rarity"], 1) for i in items]
    return random.choices(items, weights=weights, k=1)[0]


def roll_coins(dice="2d6", multiplier=10):
    """Freier Münzwurf (keine SRD-Tabelle): Würfel x Multiplikator in GP."""
    m = dice.lower().replace(" ", "")
    if "d" not in m:
        return 0
    n, sides = m.split("d")
    n = int(n or 1)
    sides = int(sides)
    return sum(random.randint(1, sides) for _ in range(n)) * multiplier


# HG -> vorgeschlagene Seltenheit (SRD enthält keine Monster-Schatztabellen,
# daher regelbasierter Vorschlag auf Basis des HG)
CR_RARITY = [
    (0.999, ["common", "uncommon"]),
    (4, ["uncommon", "rare"]),
    (8, ["rare", "rare", "uncommon"]),
    (12, ["rare", "very rare"]),
    (16, ["very rare", "very rare", "rare"]),
    (999, ["legendary", "very rare"]),
]

def suggest_rarity_for_cr(cr_value):
    for limit, options in CR_RARITY:
        if cr_value <= limit:
            return random.choice(options)
    return "legendary"

def propose_encounter_loot(monsters):
    """Schatzvorschlag fürs Encounter: pro Monster ein Beuteeintrag
    (Seltenheit aus Monster-HG) plus Münzen skaliert mit Anzahl/HG."""
    data = load_treasure()
    loot = []
    for m in monsters:
        rarity = suggest_rarity_for_cr(m["cr_value"])
        entry = {"monster": m["name"], "cr": m["cr"], "rarity": rarity,
                 "item": roll_magic_item(data, rarity),
                 "trinket": roll_trinket(data)}
        loot.append(entry)
    total_cr = sum(m["cr_value"] for m in monsters)
    base = max(1, int(total_cr * 2))
    coins = roll_coins(f"{base}d6", 10) if monsters else 0
    return {"loot": loot, "coins": coins, "total_cr": total_cr}

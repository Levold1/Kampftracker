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

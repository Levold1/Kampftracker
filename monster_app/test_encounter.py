import json
from encounter import total_xp, adjusted_xp, difficulty, monster_multiplier, party_thresholds

monsters = {m["name"]: m for m in json.load(open("monsters.json"))}

def check(cond, msg):
    assert cond, msg
    print("OK:", msg)

check(monster_multiplier(1) == 1.0, "1 Monster: x1")
check(monster_multiplier(2) == 1.5, "2 Monster: x1.5")
check(monster_multiplier(4) == 2.0, "4 Monster: x2")
check(monster_multiplier(8) == 2.5, "8 Monster: x2.5")
check(monster_multiplier(12) == 3.0, "12 Monster: x3")
check(monster_multiplier(20) == 4.0, "20 Monster: x4")

goblin = monsters["Goblin Minion"]
check(goblin["xp"] == 25 and goblin["hp"] == 7, "Goblin Minion XP/HP korrekt")

four_goblins = [goblin] * 4
check(total_xp(four_goblins) == 100, "4 Goblin Minions = 100 XP")
check(adjusted_xp(four_goblins) == 200, "4 Monster -> x2 = 200 XP angepasst")

label, xp, th = difficulty(4, 1, four_goblins)
check(th == (200, 300, 400, 600), "Gruppe 4x Stufe 1: Schwellen 200/300/400/600")
check(label == "Leicht", "4 Goblin Minions vs 4x Stufe 1 = Leicht")

label, xp, th = difficulty(4, 1, [monsters["Aboleth"]])
check(label == "Tödlich", "Aboleth (5900 XP) vs 4x Stufe 1 = Tödlich")

label, xp, th = difficulty(4, 5, [monsters["Wolf"], monsters["Wolf"], monsters["Wolf"]])
check(total_xp([monsters["Wolf"]] * 3) == 150 and adjusted_xp([monsters["Wolf"]] * 3) == 300, "3 Wölfe = 300 XP angepasst")
check(th == (2000, 3000, 4400, 6800), "Gruppe 4x Stufe 5: Schwellen 2000/3000/4400/6800")
check(label == "Trivial", "3 Wölfe vs 4x Stufe 5 = Trivial")

label, _, _ = difficulty(4, 3, [monsters["Goblin Boss"], monsters["Goblin Warrior"], monsters["Goblin Warrior"], monsters["Goblin Minion"], monsters["Goblin Minion"]])
# XP: 200+50+50+25+25=350, 5 Monster -> x2 = 700; Schwellen Stufe 3 x4: 600/900/1600/2400 -> Leicht
check(label == "Leicht", "5 Goblins vs 4x Stufe 3 = Leicht (700 >= 600)")

print("Alle Tests bestanden.")

from encounter import total_cr, equivalent_cr
check(abs(total_cr(four_goblins) - 0.5) < 1e-9, "HG-Summe 4x Goblin Minion = 0.5")
check(equivalent_cr(200) == "1", "200 XP angepasst ≈ HG 1")
check(equivalent_cr(5900) == "10", "5900 XP angepasst ≈ HG 10")
check(equivalent_cr(0) == "0", "0 XP ≈ HG 0")
print("CR-Tests bestanden.")

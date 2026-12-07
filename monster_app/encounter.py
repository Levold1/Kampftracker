"""Encounter-Schwierigkeit nach den offiziellen D&D 5.5 (2024) Regeln.

XP-Schwellen pro Charakter je Stufe (2024 DMG, 'Combat Encounter Difficulty')
und Multiplikator nach Anzahl der Monster.
"""

XP_THRESHOLDS = {
    1:  (50, 75, 100, 150),
    2:  (100, 150, 200, 400),
    3:  (150, 225, 400, 600),
    4:  (250, 375, 500, 750),
    5:  (500, 750, 1100, 1700),
    6:  (600, 1000, 1400, 2100),
    7:  (750, 1300, 1700, 2600),
    8:  (1000, 1600, 2100, 3100),
    9:  (1300, 2000, 2600, 3900),
    10: (1400, 2200, 3000, 4500),
    11: (1600, 2600, 3600, 5400),
    12: (2000, 3100, 4200, 6200),
    13: (2200, 3600, 4900, 7200),
    14: (2500, 4000, 5500, 8000),
    15: (2800, 4500, 6400, 9300),
    16: (3200, 5100, 7200, 10700),
    17: (3900, 6200, 8800, 13200),
    18: (4200, 6700, 9500, 14200),
    19: (4900, 7900, 11700, 17200),
    20: (5700, 9100, 13200, 22000),
}

DIFFICULTIES = ["Leicht", "Mittel", "Schwer", "Tödlich"]

def monster_multiplier(count):
    if count <= 0:
        return 0.0
    if count == 1:
        return 1.0
    if count == 2:
        return 1.5
    if count <= 6:
        return 2.0
    if count <= 10:
        return 2.5
    if count <= 14:
        return 3.0
    return 4.0

def total_xp(monsters):
    return sum(m["xp"] for m in monsters)

def adjusted_xp(monsters):
    return int(total_xp(monsters) * monster_multiplier(len(monsters)))

def party_thresholds(party_size, level):
    easy, medium, hard, deadly = XP_THRESHOLDS[level]
    return tuple(t * party_size for t in (easy, medium, hard, deadly))

def difficulty(party_size, level, monsters):
    """Gibt (label, adjusted_xp, thresholds) zurück."""
    xp = adjusted_xp(monsters)
    easy, medium, hard, deadly = party_thresholds(party_size, level)
    if xp >= deadly:
        label = DIFFICULTIES[3]
    elif xp >= hard:
        label = DIFFICULTIES[2]
    elif xp >= medium:
        label = DIFFICULTIES[1]
    elif xp >= easy:
        label = DIFFICULTIES[0]
    else:
        label = "Trivial"
    return label, xp, (easy, medium, hard, deadly)

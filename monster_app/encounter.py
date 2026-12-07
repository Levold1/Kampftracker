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

# Offizielle XP pro HG (2024 DMG)
CR_XP = [
    ("0", 10), ("1/8", 25), ("1/4", 50), ("1/2", 100), ("1", 200), ("2", 450),
    ("3", 700), ("4", 1100), ("5", 1800), ("6", 2300), ("7", 2900), ("8", 3900),
    ("9", 5000), ("10", 5900), ("11", 7200), ("12", 8400), ("13", 10000),
    ("14", 11500), ("15", 13000), ("16", 15000), ("17", 18000), ("18", 20000),
    ("19", 22000), ("20", 25000), ("21", 33000), ("22", 41000), ("23", 50000),
    ("24", 62000), ("25", 75000), ("26", 90000), ("27", 105000), ("28", 120000),
    ("29", 135000), ("30", 155000),
]

def total_cr(monsters):
    return sum(m["cr_value"] for m in monsters)

def equivalent_cr(adjusted_xp_value):
    """HG, dessen XP dem angepassten Encounter-XP am nächsten kommt (abgerundet)."""
    best = "0"
    for cr, xp in CR_XP:
        if xp <= adjusted_xp_value:
            best = cr
        else:
            break
    return best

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

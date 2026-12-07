import json, os, re, sys
from pypdf import PdfReader

BASE = os.path.dirname(os.path.abspath(__file__))
EN = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE, "SRD_CC_v5.2.1.pdf")

RARITY_LINE = re.compile(r"^(Wondrous Item|Weapon|Armor|Ring|Rod|Staff|Wand|Potion|Scroll), (Common|Uncommon|Rare|Very Rare|Legendary|Artifact)", re.M)

def parse_trinkets(reader):
    text = ""
    for i in range(25, 30):
        text += (reader.pages[i].extract_text() or "") + "\n"
    # Einträge beginnen mit zweistelliger Zahl 01-100
    entries = {}
    pat = re.compile(r"(?m)^(\d{2,3})\s+(.*?)(?=^\d{2,3}\s|\Z)", re.S)
    for m in pat.finditer(text):
        n = int(m.group(1))
        if n == 0:
            n = 100
        if 1 <= n <= 100:
            entries[n] = " ".join(m.group(2).split())
    return [{"roll": f"{n:02d}", "text": entries[n]} for n in sorted(entries)]

def parse_items(reader):
    items = []
    for i, p in enumerate(reader.pages):
        pg = i + 1
        if pg < 211:
            continue
        t = p.extract_text() or ""
        for m in RARITY_LINE.finditer(t):
            lines = [l.strip() for l in t[:m.start()].splitlines() if l.strip()]
            name = None
            for l in reversed(lines):
                if l.isdigit() or "System Reference Document" in l:
                    continue
                name = l
                break
            if name and len(name) <= 60:
                items.append({"name": name, "category": m.group(1),
                              "rarity": m.group(2).lower(), "page": pg})
    seen = set()
    out = []
    for it in items:
        k = (it["name"], it["rarity"])
        if k in seen:
            continue
        seen.add(k)
        out.append(it)
    return out

def main():
    r = PdfReader(EN)
    data = {"trinkets": parse_trinkets(r), "magic_items": parse_items(r)}
    json.dump(data, open(os.path.join(BASE, "treasure.json"), "w"), ensure_ascii=False, indent=1)
    print("trinkets:", len(data["trinkets"]), "| magic items:", len(data["magic_items"]))
    from collections import Counter
    print(Counter(i["rarity"] for i in data["magic_items"]))
    print("sample:", data["magic_items"][:3])
    print("trinket sample:", data["trinkets"][:2], data["trinkets"][-1])

if __name__ == "__main__":
    main()

import json, os, re, sys
from pypdf import PdfReader

BASE = os.path.dirname(os.path.abspath(__file__))
EN = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE, "SRD_CC_v5.2.1.pdf")

SIZE = r"(?:Tiny|Small|Medium|Large|Huge|Gargantuan)"
AC_EN = re.compile(r"^AC\s+(\d+)\s+Initiative\s+([+-]?\d+)\s+\((\d+)\)", re.M)
HP_EN = re.compile(r"^HP\s+(\d+)\s+\(([^)]+)\)", re.M)
SPEED_EN = re.compile(r"^Speed\s+(.+)$", re.M)
CR_EN = re.compile(r"^CR\s+(\d+(?:/\d+)?)\s+\(XP\s+([\d,]+)(?:[^;)]*;\s*PB\s+([+-]?\d+))?\)", re.M)
AC_DE = re.compile(r"^RK\s+(\d+)\s+Initiative\s+([+-]?\d+)\s+\((\d+)\)", re.M)

ACTION_BLACKLIST = {"attacks", "damage", "the target", "it", "a"}

def cr_to_float(cr):
    if "/" in cr:
        n, d = cr.split("/")
        return float(n) / float(d)
    return float(cr)

def parse_entries(block):
    if not block:
        return []
    entries = []
    pat = re.compile(r"(?m)^([A-ZÀ-Ü][A-Za-zÀ-öø-ÿ0-9 '\-(),]+?)\.\s")
    matches = list(pat.finditer(block))
    for i, m in enumerate(matches):
        name = m.group(1).strip()
        if name.lower() in ACTION_BLACKLIST or len(name) > 45:
            continue
        end = matches[i + 1].start() if i + 1 < len(matches) else len(block)
        text = " ".join(block[m.end():end].split())
        entries.append({"name": name, "text": text,
                        "is_attack": bool(re.search(r"Attack Roll|Saving Throw", text))})
    return entries

def split_sections(text):
    heads = ["Traits", "Actions", "Bonus Actions", "Reactions", "Legendary Actions"]
    pat = re.compile(r"(?m)^(" + "|".join(heads) + r")\s*$")
    parts = {}
    matches = list(pat.finditer(text))
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        parts[m.group(1)] = text[m.end():end].strip()
    return parts

def parse_monsters(path, ac_re, chapter_min_page):
    r = PdfReader(path)
    pages = [(i + 1, p.extract_text() or "") for i, p in enumerate(r.pages)]
    anchors = []
    for pg, t in pages:
        if pg < chapter_min_page:
            continue
        for m in ac_re.finditer(t):
            anchors.append((pg, t, m))
    out = []
    for idx, (pg, t, m) in enumerate(anchors):
        before = t[:m.start()]
        lines = [l.strip() for l in before.splitlines() if l.strip()]
        name = None
        size_type = None
        for j in range(len(lines) - 1, -1, -1):
            if re.match(rf"^{SIZE}\s", lines[j]) and "," in lines[j]:
                size_type = lines[j]
                if j > 0:
                    name = lines[j - 1]
                break
        if not name or not re.match(r"^[A-ZÀ-Ü]", name) or len(name) > 60 or name.isdigit():
            continue
        if idx + 1 < len(anchors) and anchors[idx + 1][0] == pg and anchors[idx + 1][1] is t:
            next_start = anchors[idx + 1][2].start()
        else:
            next_start = len(t)
        start = t.find(name, max(0, m.start() - 200))
        if start < 0:
            continue
        block = t[start:next_start]
        hpm = HP_EN.search(block)
        crm = CR_EN.search(block)
        if not hpm or not crm:
            continue
        spm = SPEED_EN.search(block)
        sections = split_sections(block)
        out.append({
            "name": name,
            "size_type_alignment": size_type,
            "ac": int(m.group(1)),
            "initiative_mod": int(m.group(2)),
            "initiative_score": int(m.group(3)),
            "hp": int(hpm.group(1)),
            "hp_dice": " ".join(hpm.group(2).split()),
            "speed": " ".join(spm.group(1).split()) if spm else "",
            "cr": crm.group(1),
            "cr_value": cr_to_float(crm.group(1)),
            "xp": int(crm.group(2).replace(",", "")),
            "pb": int(crm.group(3)) if crm.group(3) else None,
            "traits": parse_entries(sections.get("Traits", "")),
            "actions": parse_entries(sections.get("Actions", "")),
            "bonus_actions": parse_entries(sections.get("Bonus Actions", "")),
            "reactions": parse_entries(sections.get("Reactions", "")),
            "legendary_actions": parse_entries(sections.get("Legendary Actions", "")),
            "page": pg,
        })
    seen = set()
    deduped = []
    for m in out:
        k = (m["name"], m["hp"], m["page"])
        if k in seen:
            continue
        seen.add(k)
        deduped.append(m)
    return deduped

def parse_de_names(path, chapter_min_page):
    r = PdfReader(path)
    names = []
    for i, p in enumerate(r.pages):
        pg = i + 1
        if pg < chapter_min_page:
            continue
        t = p.extract_text() or ""
        for m in AC_DE.finditer(t):
            lines = [l.strip() for l in t[:m.start()].splitlines() if l.strip()]
            for j in range(len(lines) - 1, -1, -1):
                if re.match(r"^(Winzig|Klein|Mittel|Groß|Riesig|Gigantisch)\s", lines[j]) and "," in lines[j]:
                    if j > 0 and re.match(r"^[A-ZÀ-Ü]", lines[j - 1]) and len(lines[j - 1]) <= 60:
                        names.append(lines[j - 1])
                    break
    return names

def main():
    en = parse_monsters(EN, AC_EN, 255)
    print("EN monsters:", len(en))
    json.dump(en, open(os.path.join(BASE, "monsters.json"), "w"), ensure_ascii=False, indent=1)
    for m in en[:2] + en[-2:]:
        print(m["name"], "|", m.get("name_de"), "| CR", m["cr"], "| HP", m["hp"],
              "| attacks:", [a["name"] for a in m["actions"] if a["is_attack"]])

if __name__ == "__main__":
    main()

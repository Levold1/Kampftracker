# D&D 5.5 SRD Encounter-Builder

Desktop-App (Python + Tkinter, nur Standardbibliothek) auf Basis der SRD 5.2.1
(CC-BY). Datenquelle: englisches Original `SRD_CC_v5.2.1.pdf` (Monster-Anhang,
281 Monster, geparst in `monsters.json`).

## Funktionen
- Monstersuche per Name, Anzeige von HP, Würfel, RK, Initiative, HG/XP und allen Angriffen
- Encounter zusammenstellen (Monster mehrfach hinzufügbar), speichern/laden als JSON
- Schwierigkeitsberechnung nach offiziellen 5.5-Regeln: XP-Schwellen je Spieleranzahl/Stufe
  plus Multiplikator nach Monsteranzahl (Leicht/Mittel/Schwer/Tödlich/Trivial)
- Kampf-Tracker: Initiative pro Runde neu würfeln (W20 + Initiative-Modifikator), HP-Verfolgung
- Schatzgenerator auf SRD-Basis: W100-Trinket-Tabelle, zufälliges Magieitem nach Seltenheit (195 SRD-Items), freier Münzwurf

## Start (macOS)
    python3 parse_srd.py        # einmalig: monsters.json aus der SRD-PDF erzeugen
    python3 app.py              # App starten (python3 von python.org oder Homebrew bringt Tkinter mit)

## Tests
    python3 test_encounter.py

## Dateien
- `parse_srd.py` – PDF-Parser (SRD 5.2.1 Monster-Anhang -> monsters.json)
- `monsters.json` – 281 Monster mit HP, RK, HG/XP, Aktionen/Angriffen
- `encounter.py` – XP-Tabelle 2024 + Multiplikator + Schwierigkeitsfunktion
- `app.py` – Tkinter-Oberfläche
- `parse_treasure.py` / `treasure.json` / `treasure.py` – Schatzgenerator (SRD-Trinkets + SRD-Magieitems)
- `test_encounter.py`, `test_treasure.py` – Logik-Tests

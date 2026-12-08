import json
import os
import random
import tkinter as tk
from tkinter import messagebox, simpledialog, ttk

from encounter import adjusted_xp, difficulty, equivalent_cr, total_cr, total_xp
from treasure import load_treasure, propose_encounter_loot, roll_coins, roll_magic_item, roll_trinket

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "monsters.json")
SAVE_FILE = os.path.join(BASE_DIR, "encounter.json")


def load_monsters():
    with open(DATA_FILE, encoding="utf-8") as f:
        return json.load(f)


class MonsterApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("D&D 5.5 SRD Encounter-Builder")
        self.geometry("1024x600")
        self.monsters = load_monsters()
        self.encounter = []          # Liste von Monster-Dicts (mit Instanz-ID)
        self.next_id = 1
        self.round = 1
        self.combatants = []         # [{"id", "monster", "hp", "max_hp", "init"}]
        self._build_ui()

    def _build_ui(self):
        top = ttk.Frame(self)
        top.pack(fill="x", padx=6, pady=4)

        ttk.Label(top, text="Monster suchen:").pack(side="left")
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *a: self.refresh_results())
        ttk.Entry(top, textvariable=self.search_var, width=30).pack(side="left", padx=4)

        ttk.Label(top, text="Spieleranzahl:").pack(side="left", padx=(16, 2))
        self.party_size = tk.IntVar(value=4)
        self.party_size.trace_add("write", lambda *a: self.update_difficulty())
        ttk.Spinbox(top, from_=1, to=10, textvariable=self.party_size, width=4).pack(side="left")
        ttk.Label(top, text="Stufe:").pack(side="left", padx=(8, 2))
        self.party_level = tk.IntVar(value=1)
        self.party_level.trace_add("write", lambda *a: self.update_difficulty())
        ttk.Spinbox(top, from_=1, to=20, textvariable=self.party_level, width=4).pack(side="left")

        main = ttk.Frame(self)
        main.pack(fill="both", expand=True, padx=6, pady=2)

        left = ttk.Frame(main, width=320)
        left.pack(side="left", fill="y")
        left.pack_propagate(False)
        ttk.Label(left, text="Suchergebnisse").pack(anchor="w")
        ttk.Button(left, text="Zum Encounter hinzufügen", command=self.add_selected).pack(fill="x", pady=2)
        self.results = tk.Listbox(left, height=22)
        self.results.pack(fill="both", expand=True, pady=2)
        self.results.bind("<<ListboxSelect>>", lambda e: self.show_detail())

        mid = ttk.Frame(main)
        mid.pack(side="left", fill="both", expand=True, padx=6)
        ttk.Label(mid, text="Monster-Details").pack(anchor="w")
        self.detail = tk.Text(mid, wrap="word")
        self.detail.pack(fill="both", expand=True)

        right = ttk.Frame(main, width=380)
        right.pack(side="right", fill="y")
        right.pack_propagate(False)
        ttk.Label(right, text="Encounter").pack(anchor="w")
        self.enc_list = tk.Listbox(right, height=7)
        self.enc_list.pack(fill="x", pady=2)
        btns = ttk.Frame(right)
        btns.pack(fill="x")
        ttk.Button(btns, text="Entfernen", command=self.remove_selected_encounter).pack(side="left")
        ttk.Button(btns, text="Leeren", command=self.clear_encounter).pack(side="left", padx=4)
        ttk.Button(btns, text="Speichern", command=self.save_encounter).pack(side="left", padx=4)
        ttk.Button(btns, text="Laden", command=self.load_encounter).pack(side="left")
        self.diff_label = ttk.Label(right, text="Schwierigkeit: –", font=("TkDefaultFont", 10, "bold"))
        self.diff_label.pack(anchor="w", pady=(4, 0))
        self.diff_detail = ttk.Label(right, text="", justify="left")
        self.diff_detail.pack(anchor="w")
        ttk.Button(right, text="Kampf starten / Initiative würfeln", command=self.start_combat).pack(fill="x", pady=(6, 2))
        ttk.Label(right, text=f"Runde: {self.round}").pack(anchor="w")
        self.round_label = right.winfo_children()[-1]
        ttk.Button(right, text="Nächste Runde (neu würfeln)", command=self.next_round).pack(fill="x", pady=2)
        ttk.Separator(right).pack(fill="x", pady=4)
        ttk.Label(right, text="Schatzgenerator (SRD)").pack(anchor="w")
        rar_frame = ttk.Frame(right)
        rar_frame.pack(fill="x", pady=2)
        ttk.Label(rar_frame, text="Seltenheit:").pack(side="left")
        self.rarity_var = tk.StringVar(value="zufällig")
        ttk.Combobox(rar_frame, textvariable=self.rarity_var, state="readonly", width=12,
                     values=["zufällig", "common", "uncommon", "rare", "very rare", "legendary"]).pack(side="left", padx=4)
        coin_frame = ttk.Frame(right)
        coin_frame.pack(fill="x", pady=2)
        ttk.Label(coin_frame, text="Münzen (GP):").pack(side="left")
        self.coin_var = tk.StringVar(value="2d6x10")
        ttk.Entry(coin_frame, textvariable=self.coin_var, width=10).pack(side="left", padx=4)
        ttk.Button(right, text="Schatz würfeln", command=self.open_treasure).pack(fill="x", pady=2)

        bottom = ttk.Frame(self)
        bottom.pack(fill="both", expand=True, padx=6, pady=4)
        ttk.Label(bottom, text="Kampf-Tracker (Initiative + HP)").pack(anchor="w")
        cols = ("name", "init", "hp")
        self.tracker = ttk.Treeview(bottom, columns=cols, show="headings", height=7)
        self.tracker.heading("name", text="Monster")
        self.tracker.heading("init", text="Initiative")
        self.tracker.heading("hp", text="HP (aktuell/max)")
        self.tracker.pack(fill="both", expand=True, pady=2)
        dmg_frame = ttk.Frame(bottom)
        dmg_frame.pack(fill="x")
        ttk.Label(dmg_frame, text="Schaden/Heilung:").pack(side="left")
        self.dmg_var = tk.IntVar(value=0)
        ttk.Entry(dmg_frame, textvariable=self.dmg_var, width=6).pack(side="left", padx=4)
        ttk.Button(dmg_frame, text="Auf Auswahl anwenden", command=self.apply_damage).pack(side="left", padx=4)
        ttk.Label(dmg_frame, text="HP direkt setzen auf:").pack(side="left", padx=(12, 2))
        self.hp_var = tk.IntVar(value=0)
        ttk.Entry(dmg_frame, textvariable=self.hp_var, width=6).pack(side="left", padx=4)
        ttk.Button(dmg_frame, text="HP setzen", command=self.set_hp).pack(side="left", padx=4)
        ttk.Button(dmg_frame, text="Ausgewähltes entfernen (besiegt)", command=self.remove_combatant).pack(side="left", padx=4)

        self.refresh_results()
        self.refresh_encounter()

    def refresh_results(self):
        q = self.search_var.get().strip().lower()
        self.results.delete(0, "end")
        self._result_monsters = [m for m in self.monsters if not q or q in m["name"].lower()]
        for m in self._result_monsters[:200]:
            self.results.insert("end", f"{m['name']}  (CR {m['cr']})")

    def show_detail(self):
        sel = self.results.curselection()
        if not sel:
            return
        m = self._result_monsters[sel[0]]
        attacks = [a for a in m["actions"] if a["is_attack"]] or m["actions"]
        lines = [
            m["name"],
            m["size_type_alignment"],
            f"RK {m['ac']}   Initiative {m['initiative_mod']:+d} ({m['initiative_score']})",
            f"TP {m['hp']} ({m['hp_dice']})",
            f"Bewegungsrate {m['speed']}",
            f"HG {m['cr']}  (XP {m['xp']:,}, PB {m['pb']:+d})" if m["pb"] else f"HG {m['cr']}  (XP {m['xp']:,})",
            "",
            "Angriffe/Aktionen:",
        ]
        for a in attacks:
            lines.append(f"• {a['name']}: {a['text']}")
        self.detail.delete("1.0", "end")
        self.detail.insert("1.0", "\n".join(lines))

    def add_selected(self):
        sel = self.results.curselection()
        if not sel:
            messagebox.showinfo("Hinweis", "Bitte zuerst ein Monster auswählen.")
            return
        m = dict(self._result_monsters[sel[0]])
        m["instance_id"] = self.next_id
        self.next_id += 1
        self.encounter.append(m)
        self.refresh_encounter()

    def remove_selected_encounter(self):
        sel = self.enc_list.curselection()
        if sel:
            del self.encounter[sel[0]]
            self.refresh_encounter()

    def clear_encounter(self):
        self.encounter = []
        self.refresh_encounter()

    def refresh_encounter(self):
        self.enc_list.delete(0, "end")
        for m in self.encounter:
            self.enc_list.insert("end", f"{m['name']}  (CR {m['cr']}, HP {m['hp']})")
        self.update_difficulty()

    def update_difficulty(self):
        if not self.encounter:
            self.diff_label.config(text="Schwierigkeit: –")
            self.diff_detail.config(text="")
            return
        label, xp, th = difficulty(self.party_size.get(), self.party_level.get(), self.encounter)
        cr_sum = total_cr(self.encounter)
        cr_eq = equivalent_cr(xp)
        self.diff_label.config(text=f"Schwierigkeit: {label}  |  HG gesamt: {cr_sum:g} (≈ HG {cr_eq})")
        self.diff_detail.config(
            text=f"Monster-XP gesamt: {total_xp(self.encounter)}\n"
                 f"Angepasst ({len(self.encounter)} Monster): {xp} XP\n"
                 f"Schwellen Gruppe (Leicht/Mittel/Schwer/Tödlich):\n"
                 f"{th[0]} / {th[1]} / {th[2]} / {th[3]} XP")

    def save_encounter(self):
        data = {"party_size": self.party_size.get(), "party_level": self.party_level.get(),
                "monsters": [{"name": m["name"]} for m in self.encounter]}
        with open(SAVE_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
        messagebox.showinfo("Gespeichert", f"Encounter gespeichert ({len(self.encounter)} Monster).")

    def load_encounter(self):
        if not os.path.exists(SAVE_FILE):
            messagebox.showinfo("Hinweis", "Keine gespeicherte Datei gefunden.")
            return
        with open(SAVE_FILE, encoding="utf-8") as f:
            data = json.load(f)
        by_name = {m["name"]: m for m in self.monsters}
        self.encounter = []
        for entry in data.get("monsters", []):
            m = by_name.get(entry["name"])
            if m:
                m = dict(m)
                m["instance_id"] = self.next_id
                self.next_id += 1
                self.encounter.append(m)
        self.party_size.set(data.get("party_size", 4))
        self.party_level.set(data.get("party_level", 1))
        self.refresh_encounter()

    def start_combat(self):
        if not self.encounter:
            messagebox.showinfo("Hinweis", "Encounter ist leer.")
            return
        self.round = 1
        self.combatants = []
        for m in self.encounter:
            init = random.randint(1, 20) + m["initiative_mod"]
            self.combatants.append({"id": m["instance_id"], "monster": m,
                                    "hp": m["hp"], "max_hp": m["hp"], "init": init})
        self.combatants.sort(key=lambda c: c["init"], reverse=True)
        self.refresh_tracker()
        self.update_difficulty()

    def next_round(self):
        if not self.combatants:
            return
        self.round += 1
        for c in self.combatants:
            c["init"] = random.randint(1, 20) + c["monster"]["initiative_mod"]
        self.combatants.sort(key=lambda c: c["init"], reverse=True)
        self.refresh_tracker()

    def refresh_tracker(self):
        self.tracker.delete(*self.tracker.get_children())
        for c in self.combatants:
            self.tracker.insert("", "end", iid=str(c["id"]),
                                values=(c["monster"]["name"], c["init"], f"{c['hp']} / {c['max_hp']}"))
        self.round_label.config(text=f"Runde: {self.round}")

    def _selected_combatant(self):
        sel = self.tracker.selection()
        if not sel:
            messagebox.showinfo("Hinweis", "Bitte einen Kämpfer im Tracker auswählen.")
            return None
        return next(c for c in self.combatants if str(c["id"]) == sel[0])

    def apply_damage(self):
        c = self._selected_combatant()
        if not c:
            return
        amount = self.dmg_var.get()
        c["hp"] = max(0, min(c["max_hp"], c["hp"] - amount))
        self.refresh_tracker()

    def open_treasure(self):
        self.treasure_data = load_treasure()
        win = tk.Toplevel(self)
        win.title("Schatzgenerator (SRD)")
        win.geometry("400x220")
        self.treasure_text = tk.Text(win, wrap="word", height=10)
        self.treasure_text.pack(fill="both", expand=True, padx=8, pady=8)
        btns = ttk.Frame(win)
        btns.pack(pady=4)
        ttk.Button(btns, text="Neu würfeln", command=lambda: self.roll_treasure(win)).pack(side="left", padx=4)
        ttk.Button(btns, text="Schatz passend zum Encounter", command=lambda: self.roll_encounter_treasure(win)).pack(side="left", padx=4)
        self.roll_treasure(win)

    def roll_treasure(self, win):
        t = roll_trinket(self.treasure_data)
        item = roll_magic_item(self.treasure_data, self.rarity_var.get())
        coin_expr = self.coin_var.get().lower().replace("x", "*")
        coins = 0
        try:
            if "*" in coin_expr:
                dice, mult = coin_expr.split("*")
                coins = roll_coins(dice, int(mult or 10))
            else:
                coins = roll_coins(coin_expr, 1)
        except Exception:
            coins = 0
        lines = [
            f"Trinket (W100 = {t['roll']}): {t['text']}",
            f"Magischer Gegenstand ({item['rarity']}): {item['name']} ({item['category']})",
            f"Münzen: {coins} GP  (Wurf: {self.coin_var.get()})",
        ]
        self.treasure_text.delete("1.0", "end")
        self.treasure_text.insert("1.0", "\n\n".join(lines))

    def roll_encounter_treasure(self, win):
        if not self.encounter:
            messagebox.showinfo("Hinweis", "Erst Monster zum Encounter hinzufügen.")
            return
        proposal = propose_encounter_loot(self.encounter)
        lines = [f"Encounter-Schatz ({len(proposal['loot'])} Monster, HG gesamt {proposal['total_cr']:g}):", ""]
        for e in proposal["loot"]:
            lines.append(f"• {e['monster']} (HG {e['cr']}) → {e['rarity']}: {e['item']['name']}")
            lines.append(f"    Trinket (W100={e['trinket']['roll']}): {e['trinket']['text']}")
        lines += ["", f"Münzen gesamt: {proposal['coins']} GP"]
        self.treasure_text.delete("1.0", "end")
        self.treasure_text.insert("1.0", "\n".join(lines))

    def set_hp(self):
        c = self._selected_combatant()
        if not c:
            return
        c["hp"] = max(0, min(c["max_hp"], self.hp_var.get()))
        self.refresh_tracker()

    def remove_combatant(self):
        c = self._selected_combatant()
        if not c:
            return
        self.combatants.remove(c)
        self.refresh_tracker()


if __name__ == "__main__":
    app = MonsterApp()
    app.mainloop()

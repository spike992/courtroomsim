import random
import os
import datetime
from dataclasses import dataclass, field
from typing import List, Optional

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from tkinter.scrolledtext import ScrolledText

# =========================================================
# PODATKOVNI MODELI
# =========================================================

@dataclass
class ScenarioVariant:
    innocent: str
    guilty: str

@dataclass
class Scenario:
    title: str
    plaintiff_claim: str
    variant: ScenarioVariant

@dataclass
class Statement:
    role: str
    content: str

@dataclass
class Evidence:
    by_role: str
    kind: str
    content: str

@dataclass
class QAPair:
    asker: str
    responder: str
    question: str
    answer: str

@dataclass
class TrialRecord:
    scenario_title: str
    is_guilty_actual: bool
    scenario_truth_note: str
    openings: List[Statement] = field(default_factory=list)
    evidences: List[Evidence] = field(default_factory=list)
    cross: List[QAPair] = field(default_factory=list)
    verdict: Optional[str] = None
    sentence: Optional[str] = None


# =========================================================
# SCENARIOS
# =========================================================

SCENARIOS = [
    Scenario(
        title="Ukradeni sendvič",
        plaintiff_claim="Tožnik: 'Vzel si moj sendvič iz skupnega hladilnika!'",
        variant=ScenarioVariant(
            innocent="Obtoženec je pomotoma vzel napačno vrečko.",
            guilty="Obtoženec je namerno vzel sendvič."
        )
    ),
    Scenario(
        title="Razbit telefon",
        plaintiff_claim="Tožnik: 'Spustil si moj telefon!'",
        variant=ScenarioVariant(
            innocent="Telefon je bil že prej poškodovan.",
            guilty="Obtoženec je skrivaj uporabljal telefon in ga razbil."
        )
    ),
]

EVIDENCE_KINDS = ["predmet", "fotografija", "priča", "sporočilo", "časovnica"]
VERDICTS = ["KRIV", "NI KRIV", "GLOBA", "DRUŽBENOKORISTNO DELO", "OPUSTITEV ZADEVE"]


def choose_random_scenario():
    return random.choice(SCENARIOS)

def roll_guilt():
    return random.randint(1, 6) >= 4


# =========================================================
# GUI APLIKACIJA
# =========================================================

class CourtroomGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("3-igralni sodni simulator")
        self.geometry("1200x750")

        # stanje
        self.current_scenario = None
        self.is_guilty_actual = False
        self.scenario_truth_note = ""

        self.opening_plaintiff = ""
        self.opening_defendant = ""
        self.evidences = []
        self.qas = []
        self.verdict = None
        self.sentence = None

        self._build_layout()
        self._new_case()

    # -----------------------------------------------------
    # LAYOUT
    # -----------------------------------------------------

    def _build_layout(self):
        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        left = ttk.Frame(self, padding=8)
        right = ttk.Frame(self, padding=8)
        left.grid(row=0, column=0, sticky="nsew")
        right.grid(row=0, column=1, sticky="nsew")

        # ---------- PRIMER ----------
        box_case = ttk.LabelFrame(left, text="📜 Primer")
        box_case.pack(fill="x", pady=4)

        self.lbl_case_title = ttk.Label(box_case, text="Primer", font=("Segoe UI", 11, "bold"))
        self.lbl_case_title.pack(anchor="w")

        ttk.Label(box_case, text="Očitek:").pack(anchor="w")
        self.txt_claim = ScrolledText(box_case, height=3)
        self.txt_claim.pack(fill="x")
        self.txt_claim.config(state="disabled")

        self.mod_mode = tk.BooleanVar(value=False)
        cb = ttk.Checkbutton(box_case, text="Pokaži resnico", variable=self.mod_mode, command=self._toggle_truth)
        cb.pack(anchor="w")

        self.lbl_truth = ttk.Label(box_case, text="Resnica skrita", foreground="#777")
        self.lbl_truth.pack(anchor="w")

        ttk.Button(box_case, text="🔄 Nov primer", command=self._new_case).pack(anchor="e", pady=5)

        # ---------- UVODNE IZJAVE ----------
        box_open = ttk.LabelFrame(left, text="🗣️ Uvodne izjave")
        box_open.pack(fill="x", pady=4)

        ttk.Label(box_open, text="Tožnik:").pack(anchor="w")
        self.txt_open_plaintiff = ScrolledText(box_open, height=3)
        self.txt_open_plaintiff.pack(fill="x")

        ttk.Label(box_open, text="Obtoženec:").pack(anchor="w")
        self.txt_open_defendant = ScrolledText(box_open, height=3)
        self.txt_open_defendant.pack(fill="x")

        ttk.Button(box_open, text="Shrani uvode", command=self._save_openings).pack(anchor="e")

        # ---------- DOKAZI ----------
        box_e = ttk.LabelFrame(left, text="🧾 Dokazi")
        box_e.pack(fill="x", pady=4)

        f = ttk.Frame(box_e)
        f.pack(fill="x")

        ttk.Label(f, text="Stran:").grid(row=0, column=0)
        self.cmb_e_side = ttk.Combobox(f, values=["Tožnik", "Obtoženec"], state="readonly", width=12)
        self.cmb_e_side.current(0)
        self.cmb_e_side.grid(row=0, column=1)

        ttk.Label(f, text="Vrsta:").grid(row=0, column=2)
        self.cmb_e_kind = ttk.Combobox(f, values=EVIDENCE_KINDS, state="readonly", width=12)
        self.cmb_e_kind.current(0)
        self.cmb_e_kind.grid(row=0, column=3)

        self.txt_e_content = ScrolledText(box_e, height=3)
        self.txt_e_content.pack(fill="x")

        ttk.Button(box_e, text="Dodaj dokaz", command=self._add_evidence).pack(anchor="e")

        self.tree_evi = ttk.Treeview(box_e, columns=("stran", "vrsta", "opis"), show="headings", height=5)
        self.tree_evi.heading("stran", text="Stran")
        self.tree_evi.heading("vrsta", text="Vrsta")
        self.tree_evi.heading("opis", text="Opis")
        self.tree_evi.pack(fill="x", pady=3)

        ttk.Button(box_e, text="Odstrani izbran dokaz", command=self._del_selected_evidence).pack(anchor="w")

        # ---------- NAVZKRIŽNO ZASLIŠANJE ----------
        box_x = ttk.LabelFrame(left, text="❓ Navzkrižno zaslišanje")
        box_x.pack(fill="x", pady=4)

        ttk.Label(box_x, text="Smer:").pack(anchor="w")
        self.cmb_x_dir = ttk.Combobox(box_x, values=["Tožnik → Obtoženec", "Obtoženec → Tožnik"], state="readonly")
        self.cmb_x_dir.current(0)
        self.cmb_x_dir.pack(fill="x")

        ttk.Label(box_x, text="Vprašanje:").pack(anchor="w")
        self.txt_x_q = ScrolledText(box_x, height=2)
        self.txt_x_q.pack(fill="x")

        ttk.Label(box_x, text="Odgovor:").pack(anchor="w")
        self.txt_x_a = ScrolledText(box_x, height=2)
        self.txt_x_a.pack(fill="x")

        ttk.Button(box_x, text="Dodaj Q/A", command=self._add_qa).pack(anchor="e")

        self.tree_x = ttk.Treeview(box_x, columns=("vpras", "odg", "smer"), show="headings", height=5)
        self.tree_x.heading("vpras", text="Vprašanje")
        self.tree_x.heading("odg", text="Odgovor")
        self.tree_x.heading("smer", text="Smer")
        self.tree_x.pack(fill="x", pady=3)

        ttk.Button(box_x, text="Odstrani izbran Q/A", command=self._del_selected_qa).pack(anchor="w")

        # ---------- RAZSODBA ----------
        box_v = ttk.LabelFrame(left, text="⚖️ Razsodba")
        box_v.pack(fill="x", pady=4)

        ttk.Label(box_v, text="Razsodba:").pack(anchor="w")
        self.cmb_verdict = ttk.Combobox(box_v, values=VERDICTS, state="readonly")
        self.cmb_verdict.current(1)
        self.cmb_verdict.pack(fill="x")
        self.cmb_verdict.bind("<<ComboboxSelected>>", self._on_verdict_change)

        ttk.Label(box_v, text="Kazen / podrobnost:").pack(anchor="w")
        self.ent_sentence = ttk.Entry(box_v)
        self.ent_sentence.pack(fill="x")

        ttk.Button(box_v, text="Sestavi zapisnik", command=self._compile_transcript).pack(anchor="e", pady=5)

        ttk.Button(box_v, text="Shrani .txt", command=self._save_txt).pack(side="left")
        ttk.Button(box_v, text="Shrani .pdf", command=self._save_pdf).pack(side="right")

        # ---------- DESNO: ZAPISNIK ----------
        box_t = ttk.LabelFrame(right, text="📘 Zapisnik")
        box_t.pack(fill="both", expand=True)

        self.txt_transcript = ScrolledText(box_t)
        self.txt_transcript.pack(fill="both", expand=True)

    # -----------------------------------------------------
    # FUNKCIJE
    # -----------------------------------------------------

    def _toggle_truth(self):
        if self.mod_mode.get():
            self.lbl_truth.config(
                text=f"Resnica: {'KRIV' if self.is_guilty_actual else 'NI KRIV'} – {self.scenario_truth_note}",
                foreground="#a00"
            )
        else:
            self.lbl_truth.config(text="Resnica skrita", foreground="#777")

    def _new_case(self):
        self.current_scenario = choose_random_scenario()
        self.is_guilty_actual = roll_guilt()
        self.scenario_truth_note = (
            self.current_scenario.variant.guilty if self.is_guilty_actual
            else self.current_scenario.variant.innocent
        )

        self.lbl_case_title.config(text=self.current_scenario.title)
        self.txt_claim.config(state="normal")
        self.txt_claim.delete("1.0", tk.END)
        self.txt_claim.insert("1.0", self.current_scenario.plaintiff_claim)
        self.txt_claim.config(state="disabled")

        self._toggle_truth()

        # reset polj
        self.txt_open_plaintiff.delete("1.0", tk.END)
        self.txt_open_defendant.delete("1.0", tk.END)
        self.txt_e_content.delete("1.0", tk.END)
        self.txt_x_q.delete("1.0", tk.END)
        self.txt_x_a.delete("1.0", tk.END)

        self.evidences.clear()
        self.qas.clear()
        self.verdict = None
        self.sentence = None

        # reset tabele
        for i in self.tree_evi.get_children():
            self.tree_evi.delete(i)
        for i in self.tree_x.get_children():
            self.tree_x.delete(i)

        self.txt_transcript.delete("1.0", tk.END)

    def _save_openings(self):
        self.opening_plaintiff = self.txt_open_plaintiff.get("1.0", tk.END).strip()
        self.opening_defendant = self.txt_open_defendant.get("1.0", tk.END).strip()
        messagebox.showinfo("OK", "Uvodne izjave shranjene.")

    def _add_evidence(self):
        side = self.cmb_e_side.get()
        kind = self.cmb_e_kind.get()
        content = self.txt_e_content.get("1.0", tk.END).strip()
        if not content:
            messagebox.showerror("Napaka", "Vpiši vsebino dokaza.")
            return

        ev = Evidence(side, kind, content)
        self.evidences.append(ev)
        self.tree_evi.insert("", tk.END, values=(side, kind, content))

        self.txt_e_content.delete("1.0", tk.END)

    def _del_selected_evidence(self):
        sel = self.tree_evi.selection()
        if not sel:
            return
        idx = self.tree_evi.index(sel[0])
        self.tree_evi.delete(sel[0])
        del self.evidences[idx]

    def _add_qa(self):
        direction = self.cmb_x_dir.get()
        q = self.txt_x_q.get("1.0", tk.END).strip()
        a = self.txt_x_a.get("1.0", tk.END).strip()

        if not q or not a:
            messagebox.showerror("Napaka", "Vnesi vprašanje in odgovor.")
            return

        if "Tožnik → Obtoženec" in direction:
            qa = QAPair("Tožnik", "Obtoženec", q, a)
        else:
            qa = QAPair("Obtoženec", "Tožnik", q, a)

        self.qas.append(qa)
        self.tree_x.insert("", tk.END, values=(q, a, direction))

        self.txt_x_q.delete("1.0", tk.END)
        self.txt_x_a.delete("1.0", tk.END)

    def _del_selected_qa(self):
        sel = self.tree_x.selection()
        if not sel:
            return
        idx = self.tree_x.index(sel[0])
        self.tree_x.delete(sel[0])
        del self.qas[idx]

    def _on_verdict_change(self, event=None):
        v = self.cmb_verdict.get()
        if v in ("GLOBA", "DRUŽBENOKORISTNO DELO"):
            self.ent_sentence.config(state="normal")
        else:
            self.ent_sentence.config(state="disabled")
            self.ent_sentence.delete(0, tk.END)

    def _compile_transcript(self):
        v = self.cmb_verdict.get()
        s = self.ent_sentence.get().strip() if v in ("GLOBA", "DRUŽBENOKORISTNO DELO") else ""

        self.verdict = v
        self.sentence = s

        # sestavi tekst
        out = []
        out.append(f"📘 ZAPISNIK SOJENJA\n")
        out.append(f"PRIMER: {self.current_scenario.title}")
        out.append(f"OČITEK: {self.current_scenario.plaintiff_claim}\n")

        out.append(f"--- UVODNE IZJAVE ---")
        out.append(f"Tožnik:\n{self.opening_plaintiff}\n")
        out.append(f"Obtoženec:\n{self.opening_defendant}\n")

        out.append(f"--- DOKAZI ---")
        for ev in self.evidences:
            out.append(f"{ev.by_role} – {ev.kind}:\n{ev.content}\n")

        out.append("--- NAVZKRIŽNO ZASLIŠANJE ---")
        for qa in self.qas:
            out.append(f"{qa.asker} → {qa.responder}")
            out.append(f"V: {qa.question}")
            out.append(f"O: {qa.answer}\n")

        out.append("--- RAZSODBA ---")
        out.append(f"Odločitev: {self.verdict}")
        if self.sentence:
            out.append(f"Kazen: {self.sentence}\n")

        out.append("--- SKRITA RESNICA (moderator) ---")
        out.append(f"Resnica: {'KRIV' if self.is_guilty_actual else 'NI KRIV'}")
        out.append(f"Razlaga: {self.scenario_truth_note}\n")

        final_text = "\n".join(out)
        self.txt_transcript.delete("1.0", tk.END)
        self.txt_transcript.insert("1.0", final_text)

    def _save_txt(self):
        content = self.txt_transcript.get("1.0", tk.END)
        if not content.strip():
            messagebox.showerror("Napaka", "Najprej sestavi zapisnik.")
            return

        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text", "*.txt")]
        )
        if not filename:
            return

        with open(filename, "w", encoding="utf-8") as f:
            f.write(content)

        messagebox.showinfo("OK", "Zapisnik shranjen.")

    def _save_pdf(self):
        try:
            from reportlab.pdfgen import canvas
            from reportlab.lib.pagesizes import A4
        except ImportError:
            messagebox.showerror("Napaka", "Manjka reportlab.\nNamesti ga z:\npip install reportlab")
            return

        content = self.txt_transcript.get("1.0", tk.END)
        if not content.strip():
            messagebox.showerror("Napaka", "Najprej sestavi zapisnik.")
            return

        filename = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF", "*.pdf")]
        )
        if not filename:
            return

        c = canvas.Canvas(filename, pagesize=A4)
        width, height = A4

        y = height - 50
        for line in content.split("\n"):
            c.drawString(40, y, line[:100])
            y -= 14
            if y < 50:
                c.showPage()
                y = height - 50

        c.save()
        messagebox.showinfo("OK", "PDF shranjen.")


# =========================================================
# MAIN
# =========================================================

if __name__ == "__main__":
    app = CourtroomGUI()
    app.mainloop()
import os
import tkinter as tk
from tkinter import ttk, messagebox
from pyswip import Prolog

def center_to_screen(win, w=980, h=620):
    win.update_idletasks()
    sw = win.winfo_screenwidth()
    sh = win.winfo_screenheight()
    x = int((sw - w) / 2)
    y = int((sh - h) / 2.2)
    win.geometry(f"{w}x{h}+{x}+{y}")

def draw_horizontal_gradient(canvas, x0, y0, x1, y1, start, end, steps=180):
    r1, g1, b1 = start
    r2, g2, b2 = end
    w = x1 - x0
    for i in range(steps):
        r = int(r1 + (r2 - r1) * i / (steps - 1))
        g = int(g1 + (g2 - g1) * i / (steps - 1))
        b = int(b1 + (b2 - b1) * i / (steps - 1))
        color = f"#{r:02x}{g:02x}{b:02x}"
        x = x0 + int(i * w / steps)
        canvas.create_rectangle(x, y0, x + int(w / steps) + 1, y1, outline="", fill=color)

def consult_kb(prolog, filename="enquete.pl"):
    here = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.getcwd()
    path = os.path.join(here, filename)
    prolog.consult(path)

def fetch_atoms(prolog, qname):
    var = 'X'
    res = list(prolog.query(f"{qname.replace('(', f'({var},', 1)}")) if False else list(prolog.query(qname))
    vals = []
    for d in list(prolog.query(qname)):
        vals.extend(d.values())
    return sorted(set(vals))

def list_suspects(prolog):
    return [d['S'] for d in prolog.query("suspect(S)")]

def list_crimes(prolog):
    return [d['C'] for d in prolog.query("crime_type(C)")]

def explain(prolog, suspect, crime):
    guilty = bool(list(prolog.query(f"is_guilty({suspect},{crime})")))
    reasons = []
    for d in prolog.query(f"explain_guilt({suspect},{crime}, E)"):
        reasons = d['E']
    return guilty, [str(r) for r in reasons]

class App(tk.Tk):
    PALETTE = {
        "bg": "#0f172a",
        "card": "#0b1224",
        "card2": "#111b34",
        "muted": "#b7c2d8",
        "accent": "#7c3aed",
        "accent2": "#22d3ee",
        "danger": "#ef4444",
        "success": "#22c55e",
        "warning": "#f59e0b",
    }

    EVIDENCE_LABELS = {
        "has_motive": "Mobile avéré",
        "was_near_crime_scene": "Présence près de la scène",
        "has_fingerprint_on_weapon": "Empreintes sur l'arme",
        "eyewitness_identification": "Témoignage oculaire",
        "has_bank_transaction": "Transactions suspectes",
        "owns_fake_identity": "Fausse identité"
    }

    def __init__(self):
        super().__init__()
        self.title("Enquête IA")
        self.configure(bg=self.PALETTE["bg"])
        center_to_screen(self, 980, 640)
        self.minsize(900, 600)

        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Card.TFrame", background=self.PALETTE["card"], relief="flat")
        style.configure("Padded.TFrame", background=self.PALETTE["card"], padding=18)
        style.configure("Header.TLabel", background=self.PALETTE["bg"], foreground="white", font=("Segoe UI", 20, "bold"))
        style.configure("Sub.TLabel", background=self.PALETTE["bg"], foreground=self.PALETTE["muted"], font=("Segoe UI", 11))
        style.configure("Field.TLabel", background=self.PALETTE["card"], foreground="#e5e7eb", font=("Segoe UI", 11, "bold"))
        style.configure("Value.TLabel", background=self.PALETTE["card"], foreground="white", font=("Segoe UI", 11))
        style.configure("Verdict.TLabel", background=self.PALETTE["card2"], foreground="white", font=("Segoe UI", 22, "bold"))
        style.configure("TButton", font=("Segoe UI", 11, "bold"))
        style.map("TButton", foreground=[("disabled", "#9aa3b2")])

        header = tk.Canvas(self, height=130, highlightthickness=0, bg=self.PALETTE["bg"])
        header.pack(fill="x")
        draw_horizontal_gradient(header, 0, 0, 1800, 130, (124,58,237), (34,211,238))
        header.create_text(40, 40, text="Système Expert d'Enquête", anchor="nw",
                           font=("Segoe UI", 22, "bold"), fill="white")
        header.create_text(40, 80, text="Analysez les indices et obtenez un verdict éclairé",
                           anchor="nw", font=("Segoe UI", 12), fill="#e6faff")

        container = tk.Frame(self, bg=self.PALETTE["bg"])
        container.pack(fill="both", expand=True, padx=28, pady=(6, 24))

        shadow = tk.Frame(container, bg="#0a0f1e")
        shadow.place(relx=0.5, rely=0.5, anchor="center", width=880, height=420)

        card = ttk.Frame(container, style="Card.TFrame")
        card.place(relx=0.5, rely=0.5, anchor="center", width=880, height=420)

        body = ttk.Frame(card, style="Padded.TFrame")
        body.pack(fill="both", expand=True, padx=8, pady=8)

        left = ttk.Frame(body, style="Card.TFrame")
        right = ttk.Frame(body, style="Card.TFrame")
        left.pack(side="left", fill="both", expand=True, padx=(0, 12))
        right.pack(side="left", fill="both", expand=True, padx=(12, 0))

        self.prolog = Prolog()
        try:
            consult_kb(self.prolog, "enquete.pl")
        except Exception as e:
            messagebox.showerror("Erreur Prolog", f"Impossible de charger enquete.pl\n{e}")
            raise

        suspects = [d['S'] for d in self.prolog.query("suspect(S)")]
        crimes = [d['C'] for d in self.prolog.query("crime_type(C)")]

        self.suspects_display = [s.capitalize() for s in suspects]
        self.crimes_display = [c.capitalize() for c in crimes]
        self.suspects_atoms = suspects
        self.crimes_atoms = crimes

        lab1 = ttk.Label(left, text="Suspect", style="Field.TLabel")
        lab1.pack(anchor="w", pady=(4, 6))
        self.cmb_suspect = ttk.Combobox(left, values=self.suspects_display, state="readonly", font=("Segoe UI", 11))
        if self.suspects_display:
            self.cmb_suspect.current(0)
        self.cmb_suspect.pack(fill="x", pady=(0, 12))

        lab2 = ttk.Label(left, text="Type de crime", style="Field.TLabel")
        lab2.pack(anchor="w", pady=(8, 6))
        self.cmb_crime = ttk.Combobox(left, values=self.crimes_display, state="readonly", font=("Segoe UI", 11))
        if self.crimes_display:
            self.cmb_crime.current(0)
        self.cmb_crime.pack(fill="x", pady=(0, 18))

        self.btn_eval = ttk.Button(left, text="Évaluer le verdict", command=self.evaluate)
        self.btn_eval.pack(fill="x")

        self.tip = ttk.Label(left, text="Astuce : choisissez un suspect et un crime, puis cliquez sur Évaluer.",
                             style="Sub.TLabel")
        self.tip.pack(anchor="w", pady=(14, 0))

        verdict_frame = ttk.Frame(right, style="Card.TFrame")
        verdict_frame.pack(fill="x", pady=(0, 12))

        self.verdict_lbl = ttk.Label(verdict_frame, text="—", style="Verdict.TLabel", anchor="center")
        self.verdict_lbl.pack(fill="x", ipady=16, pady=(6, 8))

        sep = ttk.Separator(right, orient="horizontal")
        sep.pack(fill="x", pady=6)

        ev_title = ttk.Label(right, text="Indices valides", style="Field.TLabel")
        ev_title.pack(anchor="w", pady=(10, 4))

        self.evidence_container = ttk.Frame(right, style="Card.TFrame")
        self.evidence_container.pack(fill="both", expand=True)

        self.evidence_rows = []

        self.render_evidence_placeholders(["has_motive","was_near_crime_scene","has_fingerprint_on_weapon"])

        footer = tk.Frame(self, bg=self.PALETTE["bg"])
        footer.pack(fill="x", padx=28, pady=(0, 16))
        credit = ttk.Label(footer, text="Prolog + Tkinter · SWI-Prolog via pyswip",
                           style="Sub.TLabel")
        credit.pack(side="left")
        quit_btn = ttk.Button(footer, text="Quitter", command=self.destroy)
        quit_btn.pack(side="right")

    def render_evidence_placeholders(self, keys):
        for w in self.evidence_container.winfo_children():
            w.destroy()
        self.evidence_rows.clear()

        for key in keys:
            row = ttk.Frame(self.evidence_container, style="Card.TFrame")
            row.pack(fill="x", pady=6)
            text = self.EVIDENCE_LABELS.get(key, key)
            lab = ttk.Label(row, text=text, style="Value.TLabel")
            lab.pack(side="left")
            icon = ttk.Label(row, text="⏺", style="Value.TLabel")
            icon.pack(side="right")
            self.evidence_rows.append((key, lab, icon))

    def evaluate(self):
        s_idx = self.cmb_suspect.current()
        c_idx = self.cmb_crime.current()
        if s_idx < 0 or c_idx < 0:
            messagebox.showwarning("Sélection requise", "Veuillez choisir un suspect et un type de crime.")
            return

        suspect = self.suspects_atoms[s_idx]
        crime = self.crimes_atoms[c_idx]

        guilty, reasons = explain(self.prolog, suspect, crime)

        evmap = {
            "vol": ["has_motive","was_near_crime_scene","has_fingerprint_on_weapon"],
            "assassinat": ["has_motive","was_near_crime_scene","has_fingerprint_on_weapon","eyewitness_identification"],
            "escroquerie": ["has_motive","has_bank_transaction","owns_fake_identity"]
        }
        keys = evmap.get(crime, [])
        self.render_evidence_placeholders(keys)

        if guilty:
            text = f"COUPABLE : {suspect.capitalize()}"
            bg = self.PALETTE["success"]
        else:
            text = f"NON COUPABLE : {suspect.capitalize()}"
            bg = self.PALETTE["warning"]
        self.verdict_lbl.configure(text=text, background=bg)

        reason_set = set(reasons)
        for key, lab, icon in self.evidence_rows:
            lab.configure(foreground="#e5e7eb")
            if key in reason_set:
                icon.configure(text="✓")
            else:
                icon.configure(text="✗")

if __name__ == "__main__":
    app = App()
    app.mainloop()

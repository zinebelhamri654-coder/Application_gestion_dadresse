"""
auth_sqlite.py — Partie 5 : Auth avec SQLite
──────────────────────────────────────────────
Version SQLite de auth.py.
Les admins sont maintenant stockés dans la table 'admins' (carnet.db)
au lieu du fichier admins.txt.

La fenêtre Tkinter reste identique — seul le backend change.
"""

import tkinter as tk
import database as db


C = {
    "bg":         "#0F1117",
    "surface":    "#1A1D27",
    "surface2":   "#22263A",
    "border":     "#2E3350",
    "accent":     "#6C8EFF",
    "accent_h":   "#8AABFF",
    "danger":     "#FF5F6D",
    "success":    "#3ECFA0",
    "text":       "#E8EAF6",
    "text_muted": "#7B84A3",
    "header_bg":  "#13162B",
}


class FenetreLogin(tk.Tk):

    MAX_TENTATIVES = 3

    def __init__(self, callback_succes):
        super().__init__()
        self.callback_succes = callback_succes
        self.tentatives = 0

        self.title("Connexion — Carnet d'Adresses")
        self.geometry("400x480")
        self.resizable(False, False)
        self.configure(bg=C["bg"])

        # Initialise la DB + admin par défaut
        db.initialiser_db()
        db.initialiser_admin_par_defaut()

        self._construire_interface()
        self._centrer()

    def _centrer(self):
        self.update_idletasks()
        w = self.winfo_width()
        h = self.winfo_height()
        x = (self.winfo_screenwidth()  // 2) - (w // 2)
        y = (self.winfo_screenheight() // 2) - (h // 2)
        self.geometry(f"+{x}+{y}")

    def _construire_interface(self):
        hdr = tk.Frame(self, bg=C["header_bg"])
        hdr.pack(fill="x")
        tk.Label(hdr, text="✦", font=("Segoe UI", 28),
                 bg=C["header_bg"], fg=C["accent"], pady=20).pack()
        tk.Label(hdr, text="Carnet d'Adresses", font=("Segoe UI", 14, "bold"),
                 bg=C["header_bg"], fg=C["text"]).pack()
        tk.Label(hdr, text="Espace Administrateur", font=("Segoe UI", 9),
                 bg=C["header_bg"], fg=C["text_muted"], pady=6).pack()

        card = tk.Frame(self, bg=C["surface"], padx=28, pady=24)
        card.pack(fill="both", expand=True, padx=20, pady=20)

        # Username
        tk.Label(card, text="NOM D'UTILISATEUR", font=("Segoe UI", 8, "bold"),
                 bg=C["surface"], fg=C["text_muted"], anchor="w").pack(fill="x", pady=(0,4))
        self._border_user = tk.Frame(card, bg=C["border"], padx=1, pady=1)
        self._border_user.pack(fill="x")
        self.entry_user = tk.Entry(self._border_user, font=("Segoe UI", 11),
                                   bg=C["surface2"], fg=C["text"],
                                   insertbackground=C["accent"], relief="flat", bd=8)
        self.entry_user.pack(fill="x")
        self.entry_user.bind("<KeyRelease>", self._effacer_erreur)

        # Mot de passe
        tk.Label(card, text="MOT DE PASSE", font=("Segoe UI", 8, "bold"),
                 bg=C["surface"], fg=C["text_muted"], anchor="w").pack(fill="x", pady=(14,4))
        self._border_mdp = tk.Frame(card, bg=C["border"], padx=1, pady=1)
        self._border_mdp.pack(fill="x")
        mdp_inner = tk.Frame(self._border_mdp, bg=C["surface2"])
        mdp_inner.pack(fill="x")
        self.entry_mdp = tk.Entry(mdp_inner, font=("Segoe UI", 11),
                                  bg=C["surface2"], fg=C["text"],
                                  insertbackground=C["accent"],
                                  show="●", relief="flat", bd=8)
        self.entry_mdp.pack(side="left", fill="x", expand=True)
        self.entry_mdp.bind("<KeyRelease>", self._effacer_erreur)

        self._mdp_visible = False
        tk.Button(mdp_inner, text="👁", font=("Segoe UI", 10),
                  bg=C["surface2"], fg=C["text_muted"],
                  activebackground=C["surface2"], activeforeground=C["accent"],
                  relief="flat", cursor="hand2", bd=0, padx=8,
                  command=self._toggle_mdp).pack(side="right")

        self.lbl_erreur = tk.Label(card, text="", font=("Segoe UI", 9),
                                    fg=C["danger"], bg=C["surface"], anchor="w")
        self.lbl_erreur.pack(fill="x", pady=(8,0))
        self.lbl_tentatives = tk.Label(card, text="", font=("Segoe UI", 8),
                                        fg=C["text_muted"], bg=C["surface"], anchor="w")
        self.lbl_tentatives.pack(fill="x")

        tk.Button(card, text="  Se connecter", font=("Segoe UI", 11, "bold"),
                  bg=C["accent"], fg="white",
                  activebackground=C["accent_h"], activeforeground="white",
                  relief="flat", cursor="hand2", pady=11,
                  command=self._connecter).pack(fill="x", pady=(16,0))

        tk.Label(card, text="Compte par défaut :  admin / admin123",
                 font=("Segoe UI", 8), bg=C["surface"],
                 fg=C["text_muted"]).pack(pady=(12,0))

        self.entry_user.focus()
        self.bind("<Return>", lambda e: self._connecter())

    def _toggle_mdp(self):
        self._mdp_visible = not self._mdp_visible
        self.entry_mdp.config(show="" if self._mdp_visible else "●")

    def _effacer_erreur(self, event=None):
        self.lbl_erreur.config(text="")
        self._border_user.config(bg=C["border"])
        self._border_mdp.config(bg=C["border"])

    def _connecter(self):
        username = self.entry_user.get().strip()
        mdp      = self.entry_mdp.get()

        if not username or not mdp:
            self.lbl_erreur.config(text="  ⚠  Veuillez remplir tous les champs.")
            if not username: self._border_user.config(bg=C["danger"])
            if not mdp:      self._border_mdp.config(bg=C["danger"])
            return

        if db.verifier_connexion(username, mdp):
            self.destroy()
            self.callback_succes()
        else:
            self.tentatives += 1
            restantes = self.MAX_TENTATIVES - self.tentatives
            self._border_user.config(bg=C["danger"])
            self._border_mdp.config(bg=C["danger"])
            self.entry_mdp.delete(0, tk.END)

            if self.tentatives >= self.MAX_TENTATIVES:
                self.lbl_erreur.config(text="  ⛔  Trop de tentatives. Fermeture...")
                self.lbl_tentatives.config(text="")
                self.entry_user.config(state="disabled")
                self.entry_mdp.config(state="disabled")
                self.after(3000, self.destroy)
            else:
                self.lbl_erreur.config(text="  ⚠  Identifiants incorrects.")
                self.lbl_tentatives.config(text=f"     {restantes} tentative(s) restante(s)")
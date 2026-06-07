"""
auth.py — Partie 4 : Authentification
──────────────────────────────────────
Module d'authentification sécurisé pour l'application Carnet d'Adresses.

Fonctionnalités :
  - Hachage des mots de passe avec SHA-256 + sel (salt)
  - Stockage des comptes admins dans un fichier texte (admins.txt)
  - Fenêtre de connexion Tkinter (dark theme cohérent)
  - Compte admin par défaut créé automatiquement au 1er lancement

Format du fichier admins.txt :
  username|salt|hashed_password
  ex: admin|a3f9c2...|8b4d1e...
"""

import hashlib
import os
import secrets
import tkinter as tk
from tkinter import messagebox


# ══════════════════════════════════════════════════════════════
#  Palette — identique à main.py
# ══════════════════════════════════════════════════════════════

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

FICHIER_ADMINS = "admins.txt"


# ══════════════════════════════════════════════════════════════
#  Fonctions de hachage
# ══════════════════════════════════════════════════════════════

def _generer_sel() -> str:
    """Génère un sel aléatoire de 32 octets en hexadécimal."""
    return secrets.token_hex(32)


def _hacher(mot_de_passe: str, sel: str) -> str:
    """
    Hache un mot de passe avec SHA-256 + sel.

    Principe du sel (salt) :
      - Sans sel : deux admins avec le même mdp auraient le même hash → vulnérable
      - Avec sel : chaque hash est unique même si le mdp est identique
      - sha256(sel + mdp) → hash unique et non-réversible
    """
    contenu = (sel + mot_de_passe).encode("utf-8")
    return hashlib.sha256(contenu).hexdigest()


def _verifier(mot_de_passe: str, sel: str, hash_stocke: str) -> bool:
    """Vérifie qu'un mot de passe correspond au hash stocké."""
    return _hacher(mot_de_passe, sel) == hash_stocke


# ══════════════════════════════════════════════════════════════
#  Gestion du fichier admins.txt
# ══════════════════════════════════════════════════════════════

def _lire_admins() -> dict:
    """
    Lit admins.txt et retourne un dictionnaire :
      { username: (sel, hash) }
    """
    admins = {}
    if not os.path.exists(FICHIER_ADMINS):
        return admins
    with open(FICHIER_ADMINS, "r", encoding="utf-8") as f:
        for ligne in f:
            ligne = ligne.strip()
            if not ligne:
                continue
            parties = ligne.split("|")
            if len(parties) == 3:
                username, sel, hash_mdp = parties
                admins[username] = (sel, hash_mdp)
    return admins


def _ecrire_admins(admins: dict) -> None:
    """Écrit le dictionnaire admins dans admins.txt."""
    with open(FICHIER_ADMINS, "w", encoding="utf-8") as f:
        for username, (sel, hash_mdp) in admins.items():
            f.write(f"{username}|{sel}|{hash_mdp}\n")


def creer_admin(username: str, mot_de_passe: str) -> bool:
    """
    Crée un nouveau compte admin.
    Retourne False si le nom d'utilisateur existe déjà.
    """
    admins = _lire_admins()
    if username in admins:
        return False
    sel = _generer_sel()
    hash_mdp = _hacher(mot_de_passe, sel)
    admins[username] = (sel, hash_mdp)
    _ecrire_admins(admins)
    print(f"✅ Admin '{username}' créé.")
    return True


def verifier_connexion(username: str, mot_de_passe: str) -> bool:
    """
    Vérifie les identifiants d'un admin.
    Retourne True si username + mot_de_passe sont corrects.
    """
    admins = _lire_admins()
    if username not in admins:
        return False
    sel, hash_stocke = admins[username]
    return _verifier(mot_de_passe, sel, hash_stocke)


def _initialiser_admin_par_defaut() -> None:
    """
    Crée un compte admin par défaut si admins.txt est vide ou inexistant.
    Compte par défaut :  admin / admin123
    """
    admins = _lire_admins()
    if not admins:
        creer_admin("admin", "admin123")
        print("⚠️  Compte par défaut créé : admin / admin123")
        print("    Changez le mot de passe après connexion !")


# ══════════════════════════════════════════════════════════════
#  Fenêtre de connexion — Tkinter
# ══════════════════════════════════════════════════════════════

class FenetreLogin(tk.Tk):
    """
    Fenêtre de connexion principale.
    Si login réussi → lance le callback (qui ouvre l'app).
    Si fermée sans connexion → quitte le programme.
    """

    MAX_TENTATIVES = 3

    def __init__(self, callback_succes):
        super().__init__()
        self.callback_succes = callback_succes
        self.tentatives = 0

        self.title("Connexion — Carnet d'Adresses")
        self.geometry("400x480")
        self.resizable(False, False)
        self.configure(bg=C["bg"])

        _initialiser_admin_par_defaut()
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
        # ── Logo / Header ──────────────────────────
        hdr = tk.Frame(self, bg=C["header_bg"])
        hdr.pack(fill="x")

        tk.Label(hdr, text="✦",
                 font=("Segoe UI", 28),
                 bg=C["header_bg"], fg=C["accent"],
                 pady=20).pack()

        tk.Label(hdr, text="Carnet d'Adresses",
                 font=("Segoe UI", 14, "bold"),
                 bg=C["header_bg"], fg=C["text"]).pack()

        tk.Label(hdr, text="Espace Administrateur",
                 font=("Segoe UI", 9),
                 bg=C["header_bg"], fg=C["text_muted"],
                 pady=6).pack()

        # ── Card formulaire ────────────────────────
        card = tk.Frame(self, bg=C["surface"], padx=28, pady=24)
        card.pack(fill="both", expand=True, padx=20, pady=20)

        # Champ Nom d'utilisateur
        tk.Label(card, text="NOM D'UTILISATEUR",
                 font=("Segoe UI", 8, "bold"),
                 bg=C["surface"], fg=C["text_muted"],
                 anchor="w").pack(fill="x", pady=(0, 4))

        self._border_user = tk.Frame(card, bg=C["border"], padx=1, pady=1)
        self._border_user.pack(fill="x")
        self.entry_user = tk.Entry(self._border_user,
                                   font=("Segoe UI", 11),
                                   bg=C["surface2"], fg=C["text"],
                                   insertbackground=C["accent"],
                                   relief="flat", bd=8)
        self.entry_user.pack(fill="x")
        self.entry_user.bind("<KeyRelease>", self._effacer_erreur)

        # Champ Mot de passe
        tk.Label(card, text="MOT DE PASSE",
                 font=("Segoe UI", 8, "bold"),
                 bg=C["surface"], fg=C["text_muted"],
                 anchor="w").pack(fill="x", pady=(14, 4))

        self._border_mdp = tk.Frame(card, bg=C["border"], padx=1, pady=1)
        self._border_mdp.pack(fill="x")

        mdp_inner = tk.Frame(self._border_mdp, bg=C["surface2"])
        mdp_inner.pack(fill="x")

        self.entry_mdp = tk.Entry(mdp_inner,
                                  font=("Segoe UI", 11),
                                  bg=C["surface2"], fg=C["text"],
                                  insertbackground=C["accent"],
                                  show="●",
                                  relief="flat", bd=8)
        self.entry_mdp.pack(side="left", fill="x", expand=True)
        self.entry_mdp.bind("<KeyRelease>", self._effacer_erreur)

        # Bouton œil (afficher/masquer mdp)
        self._mdp_visible = False
        self.btn_oeil = tk.Button(mdp_inner, text="👁",
                                   font=("Segoe UI", 10),
                                   bg=C["surface2"], fg=C["text_muted"],
                                   activebackground=C["surface2"],
                                   activeforeground=C["accent"],
                                   relief="flat", cursor="hand2", bd=0,
                                   padx=8,
                                   command=self._toggle_mdp)
        self.btn_oeil.pack(side="right")

        # Label erreur
        self.lbl_erreur = tk.Label(card, text="",
                                    font=("Segoe UI", 9),
                                    fg=C["danger"], bg=C["surface"],
                                    anchor="w")
        self.lbl_erreur.pack(fill="x", pady=(8, 0))

        # Label tentatives restantes
        self.lbl_tentatives = tk.Label(card, text="",
                                        font=("Segoe UI", 8),
                                        fg=C["text_muted"], bg=C["surface"],
                                        anchor="w")
        self.lbl_tentatives.pack(fill="x")

        # Bouton Se connecter
        tk.Button(card, text="  Se connecter",
                  font=("Segoe UI", 11, "bold"),
                  bg=C["accent"], fg="white",
                  activebackground=C["accent_h"],
                  activeforeground="white",
                  relief="flat", cursor="hand2",
                  pady=11,
                  command=self._connecter).pack(fill="x", pady=(16, 0))

        # Hint compte par défaut
        tk.Label(card, text="Compte par défaut :  admin / admin123",
                 font=("Segoe UI", 8),
                 bg=C["surface"], fg=C["text_muted"]).pack(pady=(12, 0))

        # Focus + Enter
        self.entry_user.focus()
        self.bind("<Return>", lambda e: self._connecter())

    def _toggle_mdp(self):
        self._mdp_visible = not self._mdp_visible
        self.entry_mdp.config(show="" if self._mdp_visible else "●")
        self.btn_oeil.config(fg=C["accent"] if self._mdp_visible else C["text_muted"])

    def _effacer_erreur(self, event=None):
        self.lbl_erreur.config(text="")
        self._border_user.config(bg=C["border"])
        self._border_mdp.config(bg=C["border"])

    def _connecter(self):
        username = self.entry_user.get().strip()
        mdp      = self.entry_mdp.get()

        # ── Champs vides ──
        if not username or not mdp:
            self.lbl_erreur.config(text="  ⚠  Veuillez remplir tous les champs.")
            if not username:
                self._border_user.config(bg=C["danger"])
            if not mdp:
                self._border_mdp.config(bg=C["danger"])
            return

        # ── Vérification ──
        if verifier_connexion(username, mdp):
            self.destroy()               # ferme la fenêtre de login
            self.callback_succes()       # ouvre l'app principale
        else:
            self.tentatives += 1
            restantes = self.MAX_TENTATIVES - self.tentatives

            self._border_user.config(bg=C["danger"])
            self._border_mdp.config(bg=C["danger"])
            self.entry_mdp.delete(0, tk.END)

            if self.tentatives >= self.MAX_TENTATIVES:
                self.lbl_erreur.config(
                    text="  ⛔  Trop de tentatives. Application bloquée.")
                self.lbl_tentatives.config(text="")
                # Désactiver les champs et le bouton
                self.entry_user.config(state="disabled")
                self.entry_mdp.config(state="disabled")
                self.after(3000, self.destroy)  # ferme après 3s
            else:
                self.lbl_erreur.config(
                    text="  ⚠  Identifiants incorrects.")
                self.lbl_tentatives.config(
                    text=f"     {restantes} tentative(s) restante(s)")
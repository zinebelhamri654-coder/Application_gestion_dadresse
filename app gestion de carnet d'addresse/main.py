"""
main.py — Interface Tkinter redesignée
Dark theme moderne avec cards et real-time validation
"""

import tkinter as tk
from tkinter import messagebox
from address_book import AddressBook
from contact import Contact


# ══════════════════════════════════════════════════════════════
#  Palette de couleurs — Dark theme élégant
# ══════════════════════════════════════════════════════════════

C = {
    "bg":          "#0F1117",   # fond principal
    "surface":     "#1A1D27",   # cartes / fenêtres
    "surface2":    "#22263A",   # champs / inputs
    "border":      "#2E3350",   # bordures subtiles
    "accent":      "#6C8EFF",   # bleu-violet principal
    "accent_h":    "#8AABFF",   # hover de l'accent
    "danger":      "#FF5F6D",   # rouge erreur
    "success":     "#3ECFA0",   # vert succès
    "text":        "#E8EAF6",   # texte principal
    "text_muted":  "#7B84A3",   # texte secondaire
    "header_bg":   "#13162B",   # fond header
    "btn_del":     "#FF5F6D",   # bouton supprimer
    "btn_del_h":   "#FF3B4A",
    "btn_det":     "#3ECFA0",   # bouton détails
    "btn_det_h":   "#2DB88C",
    "listsel":     "#252B4A",   # sélection listbox
}


# ══════════════════════════════════════════════════════════════
#  Fenêtre d'ajout — redesignée avec validation inline
# ══════════════════════════════════════════════════════════════

class FenetreAjout(tk.Toplevel):

    def __init__(self, parent, callback_succes):
        super().__init__(parent)
        self.callback_succes = callback_succes
        self.title("Nouveau contact")
        self.resizable(False, False)
        self.grab_set()
        self.configure(bg=C["bg"])
        self._construire_interface()
        self._centrer(parent)

    def _centrer(self, parent):
        self.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width()  // 2) - (self.winfo_width()  // 2)
        y = parent.winfo_y() + (parent.winfo_height() // 2) - (self.winfo_height() // 2)
        self.geometry(f"+{x}+{y}")

    def _construire_interface(self):
        # ── Header ──
        hdr = tk.Frame(self, bg=C["header_bg"])
        hdr.pack(fill="x")
        tk.Label(hdr, text="✦  Nouveau Contact",
                 font=("Segoe UI", 13, "bold"),
                 bg=C["header_bg"], fg=C["accent"],
                 pady=14).pack(side="left", padx=20)

        # ── Card centrale ──
        card = tk.Frame(self, bg=C["surface"],
                        padx=24, pady=20)
        card.pack(fill="both", expand=True, padx=16, pady=16)

        champs = [
            ("nom",       "Nom",       "ex : Benali"),
            ("prenom",    "Prénom",    "ex : Oumaima"),
            ("telephone", "Téléphone", "10 chiffres"),
            ("email",     "Email",     "prenom@domaine.com"),
        ]

        self.entries = {}
        self.err_labels = {}

        for cle, label_txt, ph in champs:
            # Label
            tk.Label(card, text=label_txt.upper(),
                     font=("Segoe UI", 8, "bold"),
                     bg=C["surface"], fg=C["text_muted"],
                     anchor="w").pack(fill="x", pady=(8, 2))

            # Frame input (simuler bordure colorable)
            border_frame = tk.Frame(card, bg=C["border"],
                                    padx=1, pady=1)
            border_frame.pack(fill="x")

            entry = tk.Entry(border_frame,
                             font=("Segoe UI", 11),
                             bg=C["surface2"], fg=C["text"],
                             insertbackground=C["accent"],
                             relief="flat", bd=6)
            entry.insert(0, ph)
            entry.config(fg=C["text_muted"])
            entry.pack(fill="x")

            self.entries[cle] = entry
            self.entries[cle + "_border"] = border_frame

            # Placeholder behavior
            def on_focus_in(e, en=entry, p=ph):
                if en.get() == p:
                    en.delete(0, tk.END)
                    en.config(fg=C["text"])
            def on_focus_out(e, en=entry, p=ph):
                if not en.get():
                    en.insert(0, p)
                    en.config(fg=C["text_muted"])

            entry.bind("<FocusIn>",  on_focus_in)
            entry.bind("<FocusOut>", on_focus_out)

            # Real-time validation
            entry.bind("<KeyRelease>", lambda e, k=cle: self._validate_field(k))

            # Label erreur
            lbl_err = tk.Label(card, text="",
                               font=("Segoe UI", 8),
                               fg=C["danger"], bg=C["surface"],
                               anchor="w")
            lbl_err.pack(fill="x")
            self.err_labels[cle] = lbl_err

        # Focus sur le premier champ
        nom_entry = self.entries["nom"]
        nom_entry.delete(0, tk.END)
        nom_entry.config(fg=C["text"])
        nom_entry.after(100, nom_entry.focus)

        # ── Boutons ──
        frame_btn = tk.Frame(self, bg=C["bg"])
        frame_btn.pack(fill="x", padx=16, pady=(0, 16))

        btn_add = tk.Button(frame_btn, text="  Ajouter le contact",
                            font=("Segoe UI", 10, "bold"),
                            bg=C["accent"], fg="white",
                            activebackground=C["accent_h"],
                            activeforeground="white",
                            relief="flat", cursor="hand2",
                            pady=10, command=self._valider)
        btn_add.pack(side="left", fill="x", expand=True, padx=(0, 6))

        btn_cancel = tk.Button(frame_btn, text="Annuler",
                               font=("Segoe UI", 10),
                               bg=C["surface2"], fg=C["text_muted"],
                               activebackground=C["border"],
                               activeforeground=C["text"],
                               relief="flat", cursor="hand2",
                               pady=10, command=self.destroy)
        btn_cancel.pack(side="left", padx=(6, 0), ipadx=10)

        self.bind("<Return>", lambda e: self._valider())
        self.bind("<Escape>", lambda e: self.destroy())

    def _get_value(self, cle):
        placeholders = {
            "nom": "ex : Benali", "prenom": "ex : Oumaima",
            "telephone": "10 chiffres", "email": "prenom@domaine.com"
        }
        val = self.entries[cle].get().strip()
        return "" if val == placeholders.get(cle, "") else val

    def _validate_field(self, cle):
        val = self._get_value(cle)
        placeholders = {"nom": "ex : Benali", "prenom": "ex : Oumaima",
                        "telephone": "10 chiffres", "email": "prenom@domaine.com"}
        # Ne valide pas si c'est encore le placeholder
        if self.entries[cle].get() == placeholders.get(cle, ""):
            return True

        if cle in ("nom", "prenom"):
            ok, msg = Contact.valider_nom(val)
        elif cle == "telephone":
            ok, msg = Contact.valider_telephone(val)
        else:
            ok, msg = Contact.valider_email(val)

        border = self.entries[cle + "_border"]
        if ok or not val:
            self.err_labels[cle].config(text="")
            border.config(bg=C["border"] if not val else C["success"])
        else:
            self.err_labels[cle].config(text="  ⚠  " + msg.replace("❌ ", ""))
            border.config(bg=C["danger"])
        return ok

    def _effacer_erreurs(self):
        for cle in ["nom", "prenom", "telephone", "email"]:
            self.err_labels[cle].config(text="")
            self.entries[cle + "_border"].config(bg=C["border"])

    def _valider(self):
        self._effacer_erreurs()
        nom       = self._get_value("nom")
        prenom    = self._get_value("prenom")
        telephone = self._get_value("telephone")
        email     = self._get_value("email")

        erreurs = False
        first_err = None

        checks = [
            ("nom",       Contact.valider_nom(nom)),
            ("prenom",    Contact.valider_nom(prenom)),
            ("telephone", Contact.valider_telephone(telephone)),
            ("email",     Contact.valider_email(email)),
        ]

        for cle, (ok, msg) in checks:
            if not ok:
                self.err_labels[cle].config(text="  ⚠  " + msg.replace("❌ ", ""))
                self.entries[cle + "_border"].config(bg=C["danger"])
                if not first_err:
                    first_err = cle
                erreurs = True
            else:
                self.entries[cle + "_border"].config(bg=C["success"])

        if erreurs:
            if first_err:
                self.entries[first_err].focus()
            return

        contact = Contact(nom, prenom, telephone, email)
        if self.callback_succes(contact):
            self.destroy()


# ══════════════════════════════════════════════════════════════
#  Fenêtre principale — Dark redesign
# ══════════════════════════════════════════════════════════════

class App(tk.Tk):

    def __init__(self):
        super().__init__()
        self.title("Carnet d'Adresses")
        self.geometry("600x640")
        self.minsize(520, 500)
        self.configure(bg=C["bg"])
        self.resizable(True, True)

        self.carnet = AddressBook("contacts.txt")
        self._construire_interface()
        self._rafraichir_liste()

    def _construire_interface(self):
        # ══ Header ════════════════════════════════
        hdr = tk.Frame(self, bg=C["header_bg"])
        hdr.pack(fill="x")

        left_hdr = tk.Frame(hdr, bg=C["header_bg"])
        left_hdr.pack(side="left", padx=20, pady=14)

        tk.Label(left_hdr, text="✦",
                 font=("Segoe UI", 18),
                 bg=C["header_bg"], fg=C["accent"]).pack(side="left", padx=(0, 8))

        tk.Label(left_hdr, text="Carnet d'Adresses",
                 font=("Segoe UI", 15, "bold"),
                 bg=C["header_bg"], fg=C["text"]).pack(side="left")

        self.lbl_stats = tk.Label(hdr, text="",
                                   font=("Segoe UI", 9),
                                   bg=C["header_bg"], fg=C["text_muted"])
        self.lbl_stats.pack(side="right", padx=20)

        # ══ Barre de recherche ═════════════════════
        frame_search = tk.Frame(self, bg=C["bg"])
        frame_search.pack(fill="x", padx=16, pady=(14, 6))

        search_border = tk.Frame(frame_search, bg=C["border"], padx=1, pady=1)
        search_border.pack(fill="x")

        inner = tk.Frame(search_border, bg=C["surface2"])
        inner.pack(fill="x")

        tk.Label(inner, text="  🔍",
                 bg=C["surface2"], fg=C["text_muted"],
                 font=("Segoe UI", 11)).pack(side="left")

        self.var_recherche = tk.StringVar()
        self.var_recherche.trace_add("write", self._on_recherche)
        tk.Entry(inner,
                 textvariable=self.var_recherche,
                 font=("Segoe UI", 11),
                 bg=C["surface2"], fg=C["text"],
                 insertbackground=C["accent"],
                 relief="flat", bd=6).pack(side="left", fill="x", expand=True)

        # ══ Liste contacts ═════════════════════════
        frame_list = tk.Frame(self, bg=C["bg"])
        frame_list.pack(fill="both", expand=True, padx=16, pady=(4, 8))

        # Bordure autour de la listbox
        list_border = tk.Frame(frame_list, bg=C["border"], padx=1, pady=1)
        list_border.pack(fill="both", expand=True)

        sb = tk.Scrollbar(list_border, orient="vertical",
                          bg=C["surface2"], troughcolor=C["bg"],
                          activebackground=C["accent"])
        sb.pack(side="right", fill="y")

        self.listbox = tk.Listbox(
            list_border,
            font=("Consolas", 10),
            bg=C["surface"],
            fg=C["text"],
            selectbackground=C["listsel"],
            selectforeground=C["accent"],
            activestyle="none",
            relief="flat", bd=0,
            highlightthickness=0,
            yscrollcommand=sb.set,
        )
        self.listbox.pack(fill="both", expand=True)
        sb.config(command=self.listbox.yview)
        self.listbox.bind("<Double-Button-1>", lambda e: self._afficher_details())

        # ══ Boutons ════════════════════════════════
        frame_btn = tk.Frame(self, bg=C["bg"])
        frame_btn.pack(fill="x", padx=16, pady=(0, 16))

        boutons = [
            ("  ＋  Ajouter",    C["accent"],   C["accent_h"],  "white", self._ouvrir_ajout),
            ("  🗑  Supprimer",  C["btn_del"],  C["btn_del_h"], "white", self._supprimer),
            ("  👁  Détails",    C["btn_det"],  C["btn_det_h"], "white", self._afficher_details),
        ]

        for texte, bg, bg_h, fg, cmd in boutons:
            btn = tk.Button(frame_btn,
                            text=texte,
                            font=("Segoe UI", 10, "bold"),
                            bg=bg, fg=fg,
                            activebackground=bg_h,
                            activeforeground=fg,
                            relief="flat", cursor="hand2",
                            pady=11, padx=8,
                            command=cmd)
            btn.pack(side="left", fill="x", expand=True, padx=3)

    def _rafraichir_liste(self, contacts=None):
        if contacts is None:
            contacts = self.carnet.tous()

        self.listbox.delete(0, tk.END)

        for i, c in enumerate(contacts):
            # Alternating row color
            line = f"  {c.nom.upper():<16} {c.prenom:<14}  ☎  {c.telephone}   @  {c.email}"
            self.listbox.insert(tk.END, line)
            bg = C["surface"] if i % 2 == 0 else C["surface2"]
            self.listbox.itemconfig(i, bg=bg, fg=C["text"])

        total = self.carnet.nombre_contacts()
        s = "s" if total > 1 else ""
        self.lbl_stats.config(text=f"{total} contact{s}")

    def _on_recherche(self, *args):
        terme = self.var_recherche.get().lower().strip()
        tous = self.carnet.tous()
        if not terme:
            self._rafraichir_liste(tous)
            return
        filtres = [c for c in tous if terme in c.nom.lower()
                   or terme in c.prenom.lower()
                   or terme in c.email.lower()
                   or terme in c.telephone]
        self._rafraichir_liste(filtres)

    def _ouvrir_ajout(self):
        FenetreAjout(self, self._ajouter_contact)

    def _ajouter_contact(self, contact: Contact) -> bool:
        succes = self.carnet.ajouter(contact)
        if succes:
            self._rafraichir_liste()
            self._toast(f"✓  {contact.prenom} {contact.nom} ajouté !", C["success"])
        else:
            self._toast(f"⚠  Email '{contact.email}' déjà utilisé.", C["danger"])
        return succes

    def _supprimer(self):
        sel = self.listbox.curselection()
        if not sel:
            self._toast("Sélectionnez un contact d'abord.", C["text_muted"])
            return
        contact = self._contact_a_index(sel[0])
        if not contact:
            return
        if messagebox.askyesno("Confirmer",
                                f"Supprimer {contact.prenom} {contact.nom} ?",
                                parent=self):
            self.carnet.supprimer(contact.nom)
            self._rafraichir_liste()
            self._toast(f"🗑  {contact.prenom} {contact.nom} supprimé.", C["btn_del"])

    def _afficher_details(self):
        sel = self.listbox.curselection()
        if not sel:
            self._toast("Sélectionnez un contact d'abord.", C["text_muted"])
            return
        contact = self._contact_a_index(sel[0])
        if not contact:
            return
        messagebox.showinfo(
            f"{contact.prenom} {contact.nom}",
            f"Nom       : {contact.nom}\n"
            f"Prénom    : {contact.prenom}\n"
            f"Téléphone : {contact.telephone}\n"
            f"Email     : {contact.email}",
            parent=self
        )

    def _contact_a_index(self, index: int):
        terme = self.var_recherche.get().lower().strip()
        tous = self.carnet.tous()
        contacts = [c for c in tous if terme in c.nom.lower()
                    or terme in c.prenom.lower()
                    or terme in c.email.lower()
                    or terme in c.telephone] if terme else tous
        return contacts[index] if index < len(contacts) else None

    def _toast(self, message: str, color: str):
        """Mini notification qui disparaît après 3s."""
        toast = tk.Frame(self, bg=C["surface"], padx=14, pady=8)
        toast.place(relx=0.5, rely=0.96, anchor="s")

        tk.Label(toast, text=message,
                 font=("Segoe UI", 9, "bold"),
                 bg=C["surface"], fg=color).pack()

        self.after(3000, toast.destroy)


if __name__ == "__main__":
    app = App()
    app.mainloop()
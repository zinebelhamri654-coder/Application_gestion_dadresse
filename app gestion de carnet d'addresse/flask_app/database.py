"""
database.py — Partie 6 Flask
Colonnes : id, nom, prenom, telephone, email
DB_PATH : kaytban automatiquement nafs dossier dyal database.py
+ Migration automatique depuis contacts.txt et admins.txt
"""

import sqlite3
import hashlib
import os
import re

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH  = os.path.join(BASE_DIR, "carnet.db")


def get_connexion():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def initialiser_db():
    with get_connexion() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS contacts (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                nom       TEXT NOT NULL,
                prenom    TEXT NOT NULL,
                telephone TEXT NOT NULL,
                email     TEXT NOT NULL UNIQUE
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS admins (
                id       INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                sel      TEXT NOT NULL,
                hash_mdp TEXT NOT NULL
            )
        """)
    migrer_depuis_fichiers()


def initialiser_admin_par_defaut():
    with get_connexion() as conn:
        count = conn.execute("SELECT COUNT(*) FROM admins").fetchone()[0]
        if count == 0:
            sel = os.urandom(16).hex()
            hash_mdp = hashlib.sha256((sel + "admin123").encode()).hexdigest()
            conn.execute(
                "INSERT INTO admins (username, sel, hash_mdp) VALUES (?,?,?)",
                ("admin", sel, hash_mdp)
            )


# ══════════════════════════════════════════════════════════════
#  MIGRATION automatique depuis fichiers .txt
# ══════════════════════════════════════════════════════════════

def _extraire_lignes(contenu: str) -> list:
    """
    Extrait les lignes d'un fichier txt peu importe le séparateur :
    - newline (\n)
    - espace entre contacts (tout f wa7ed ligne)
    - combinaison des deux
    Retourne liste de lignes non-vides contenant '|'
    """
    # Normaliser : remplacer \r\n et \r par \n
    contenu = contenu.replace("\r\n", "\n").replace("\r", "\n")

    # Essayer d'abord par newline
    lignes = [l.strip() for l in contenu.split("\n") if l.strip() and "|" in l]

    # Si une seule ligne → les contacts sont séparés par espace
    # On détecte : si une ligne contient plusieurs emails (plusieurs @)
    lignes_finales = []
    for ligne in lignes:
        if ligne.count("@") > 1:
            # Plusieurs contacts collés dans une ligne → séparer par espace
            # Chaque contact = "nom|prenom|tel|email"
            # On split intelligemment : chercher pattern mot|mot|mot|email
            parties = re.split(r'\s+(?=[A-Za-z\-]+\|)', ligne)
            for p in parties:
                p = p.strip()
                if p and "|" in p:
                    lignes_finales.append(p)
        else:
            lignes_finales.append(ligne)

    return lignes_finales


def migrer_depuis_fichiers():
    contacts_txt = os.path.join(BASE_DIR, "contacts.txt")
    admins_txt   = os.path.join(BASE_DIR, "admins.txt")

    # ── Migration contacts.txt ──
    if os.path.exists(contacts_txt):
        migres = 0
        with open(contacts_txt, "r", encoding="utf-8") as f:
            contenu = f.read()

        lignes = _extraire_lignes(contenu)

        for ligne in lignes:
            champs = ligne.split("|")
            if len(champs) != 4:
                continue
            nom, prenom, telephone, email = champs
            try:
                with get_connexion() as conn:
                    conn.execute(
                        "INSERT INTO contacts (nom, prenom, telephone, email) VALUES (?,?,?,?)",
                        (nom.strip(), prenom.strip(), telephone.strip(), email.strip())
                    )
                migres += 1
            except sqlite3.IntegrityError:
                pass
        if migres > 0:
            print(f"✅ Migration : {migres} contact(s) importé(s) depuis contacts.txt")

    # ── Migration admins.txt ──
    if os.path.exists(admins_txt):
        migres = 0
        with open(admins_txt, "r", encoding="utf-8") as f:
            contenu = f.read()

        lignes = [l.strip() for l in contenu.replace("\r","").split("\n") if l.strip() and "|" in l]

        for ligne in lignes:
            champs = ligne.split("|")
            if len(champs) != 3:
                continue
            username, sel, hash_mdp = champs
            try:
                with get_connexion() as conn:
                    conn.execute(
                        "INSERT INTO admins (username, sel, hash_mdp) VALUES (?,?,?)",
                        (username, sel, hash_mdp)
                    )
                migres += 1
            except sqlite3.IntegrityError:
                pass
        if migres > 0:
            print(f"✅ Migration : {migres} admin(s) importé(s) depuis admins.txt")


# ══════════════════════════════════════════════════════════════
#  CRUD contacts
# ══════════════════════════════════════════════════════════════

def valider_email(email):
    return bool(re.match(r"^[\w.-]+@[\w.-]+\.\w{2,}$", email))


def valider_telephone(tel):
    return bool(re.match(r"^\+?[\d\s\-]{7,15}$", tel))


def ajouter_contact(nom, prenom, telephone, email):
    if not valider_email(email):
        return False, "Email invalide."
    if not valider_telephone(telephone):
        return False, "Téléphone invalide."
    try:
        with get_connexion() as conn:
            conn.execute(
                "INSERT INTO contacts (nom, prenom, telephone, email) VALUES (?,?,?,?)",
                (nom.strip(), prenom.strip(), telephone.strip(), email.strip())
            )
        return True, "Contact ajouté avec succès."
    except sqlite3.IntegrityError:
        return False, "Un contact avec cet email existe déjà."


def modifier_contact(contact_id, nom, prenom, telephone, email):
    if not valider_email(email):
        return False, "Email invalide."
    if not valider_telephone(telephone):
        return False, "Téléphone invalide."
    try:
        with get_connexion() as conn:
            conn.execute(
                "UPDATE contacts SET nom=?, prenom=?, telephone=?, email=? WHERE id=?",
                (nom.strip(), prenom.strip(), telephone.strip(), email.strip(), contact_id)
            )
        return True, "Contact modifié avec succès."
    except sqlite3.IntegrityError:
        return False, "Cet email est déjà utilisé par un autre contact."


def supprimer_contact(contact_id):
    with get_connexion() as conn:
        conn.execute("DELETE FROM contacts WHERE id=?", (contact_id,))
    return True, "Contact supprimé."


def get_contact(contact_id):
    with get_connexion() as conn:
        return conn.execute("SELECT * FROM contacts WHERE id=?", (contact_id,)).fetchone()


def lister_contacts(recherche=""):
    query = "SELECT * FROM contacts WHERE 1=1"
    params = []
    if recherche:
        query += " AND (nom LIKE ? OR prenom LIKE ? OR email LIKE ? OR telephone LIKE ?)"
        r = f"%{recherche}%"
        params.extend([r, r, r, r])
    query += " ORDER BY nom, prenom"
    with get_connexion() as conn:
        return conn.execute(query, params).fetchall()


def verifier_admin(username, mot_de_passe):
    with get_connexion() as conn:
        admin = conn.execute(
            "SELECT * FROM admins WHERE username=?", (username,)
        ).fetchone()
    if not admin:
        return False
    h = hashlib.sha256((admin["sel"] + mot_de_passe).encode()).hexdigest()
    return h == admin["hash_mdp"]
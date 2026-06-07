"""
database.py — Partie 5 : SQLite
─────────────────────────────────
Module central qui gère TOUTE la base de données SQLite.

Tables :
  - contacts  → remplace contacts.txt
  - admins    → remplace admins.txt

Le fichier carnet.db est créé automatiquement au 1er lancement.

Pourquoi SQLite plutôt qu'un fichier texte ?
─────────────────────────────────────────────
  Fichier texte  → recherche = lire TOUT le fichier ligne par ligne
  SQLite         → recherche via SQL (INDEX, WHERE) → beaucoup plus rapide
  Fichier texte  → risque de corruption si 2 écritures simultanées
  SQLite         → gestion des transactions (ACID) → données toujours cohérentes
  Fichier texte  → tri/filtre = code Python manuel
  SQLite         → ORDER BY, LIKE, COUNT… intégrés
"""

import sqlite3
import hashlib
import secrets
import csv
import os

FICHIER_DB = "carnet.db"


def get_connexion() -> sqlite3.Connection:
    """
    Retourne une connexion à la base de données.
    row_factory = sqlite3.Row → accès aux colonnes par nom (row['nom'])
    """
    conn = sqlite3.connect(FICHIER_DB)
    conn.row_factory = sqlite3.Row
    return conn


def initialiser_db() -> None:
    """
    Crée les tables si elles n'existent pas encore.
    Appelé une seule fois au démarrage de l'application.
    """
    with get_connexion() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS contacts (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                nom       TEXT    NOT NULL,
                prenom    TEXT    NOT NULL,
                telephone TEXT    NOT NULL,
                email     TEXT    NOT NULL UNIQUE
            );

            CREATE TABLE IF NOT EXISTS admins (
                id           INTEGER PRIMARY KEY AUTOINCREMENT,
                username     TEXT    NOT NULL UNIQUE,
                sel          TEXT    NOT NULL,
                hash_mdp     TEXT    NOT NULL
            );
        """)
    print(f"✅ Base de données '{FICHIER_DB}' prête.")


# ══════════════════════════════════════════════════════════════
#  CONTACTS — CRUD
# ══════════════════════════════════════════════════════════════

def ajouter_contact(nom, prenom, telephone, email) -> bool:
    """
    Insère un contact. Retourne False si l'email existe déjà (UNIQUE).
    """
    try:
        with get_connexion() as conn:
            conn.execute(
                "INSERT INTO contacts (nom, prenom, telephone, email) VALUES (?,?,?,?)",
                (nom.strip().title(), prenom.strip().title(),
                 telephone.strip(), email.strip().lower())
            )
        return True
    except sqlite3.IntegrityError:
        return False   # email déjà présent


def supprimer_contact(email: str) -> bool:
    """Supprime un contact par email. Retourne True si supprimé."""
    with get_connexion() as conn:
        cur = conn.execute("DELETE FROM contacts WHERE email = ?",
                           (email.lower(),))
        return cur.rowcount > 0


def tous_les_contacts() -> list:
    """Retourne tous les contacts triés alphabétiquement par nom."""
    with get_connexion() as conn:
        rows = conn.execute(
            "SELECT * FROM contacts ORDER BY nom COLLATE NOCASE"
        ).fetchall()
    return [dict(r) for r in rows]


def rechercher_contacts(terme: str) -> list:
    """
    Recherche dans nom, prénom, téléphone, email.
    Utilise LIKE pour une recherche partielle.
    """
    t = f"%{terme.lower()}%"
    with get_connexion() as conn:
        rows = conn.execute("""
            SELECT * FROM contacts
            WHERE LOWER(nom)       LIKE ?
               OR LOWER(prenom)    LIKE ?
               OR telephone        LIKE ?
               OR LOWER(email)     LIKE ?
            ORDER BY nom COLLATE NOCASE
        """, (t, t, t, t)).fetchall()
    return [dict(r) for r in rows]


def nombre_contacts() -> int:
    """Retourne le nombre total de contacts."""
    with get_connexion() as conn:
        return conn.execute("SELECT COUNT(*) FROM contacts").fetchone()[0]


# ══════════════════════════════════════════════════════════════
#  EXPORT CSV
# ══════════════════════════════════════════════════════════════

def exporter_csv(chemin: str = "contacts_export.csv") -> int:
    """
    Exporte tous les contacts vers un fichier CSV.
    Retourne le nombre de contacts exportés.
    """
    contacts = tous_les_contacts()
    with open(chemin, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f,
            fieldnames=["id", "nom", "prenom", "telephone", "email"])
        writer.writeheader()
        writer.writerows(contacts)
    print(f"📤 {len(contacts)} contact(s) exporté(s) vers '{chemin}'.")
    return len(contacts)


# ══════════════════════════════════════════════════════════════
#  ADMINS — authentification
# ══════════════════════════════════════════════════════════════

def _hacher(mot_de_passe: str, sel: str) -> str:
    contenu = (sel + mot_de_passe).encode("utf-8")
    return hashlib.sha256(contenu).hexdigest()


def creer_admin(username: str, mot_de_passe: str) -> bool:
    """Crée un admin. Retourne False si le username existe déjà."""
    sel     = secrets.token_hex(32)
    hash_mdp = _hacher(mot_de_passe, sel)
    try:
        with get_connexion() as conn:
            conn.execute(
                "INSERT INTO admins (username, sel, hash_mdp) VALUES (?,?,?)",
                (username, sel, hash_mdp)
            )
        print(f"✅ Admin '{username}' créé.")
        return True
    except sqlite3.IntegrityError:
        return False


def verifier_connexion(username: str, mot_de_passe: str) -> bool:
    """Vérifie les identifiants d'un admin."""
    with get_connexion() as conn:
        row = conn.execute(
            "SELECT sel, hash_mdp FROM admins WHERE username = ?",
            (username,)
        ).fetchone()
    if not row:
        return False
    return _hacher(mot_de_passe, row["sel"]) == row["hash_mdp"]


def initialiser_admin_par_defaut() -> None:
    """Crée admin/admin123 si aucun admin n'existe."""
    with get_connexion() as conn:
        count = conn.execute("SELECT COUNT(*) FROM admins").fetchone()[0]
    if count == 0:
        creer_admin("admin", "admin123")
        print("⚠️  Compte par défaut : admin / admin123")
"""
migrate.py — Migration automatique
────────────────────────────────────
Lit contacts.txt et admins.txt (Parties 2 & 4)
et importe tout dans carnet.db (Partie 5) sans perdre de données.

Appelé automatiquement au démarrage de main_p5.py si les fichiers existent.
"""

import os
import database as db

FICHIER_CONTACTS = "contacts.txt"
FICHIER_ADMINS   = "admins.txt"
SEPARATEUR       = "|"


def migrer_contacts() -> int:
    """
    Lit contacts.txt ligne par ligne et insère dans la table contacts.
    Ignore les doublons (email déjà présent).
    Retourne le nombre de contacts migrés.
    """
    if not os.path.exists(FICHIER_CONTACTS):
        return 0

    migres = 0
    with open(FICHIER_CONTACTS, "r", encoding="utf-8") as f:
        for ligne in f:
            ligne = ligne.strip()
            if not ligne:
                continue
            champs = ligne.split(SEPARATEUR)
            if len(champs) != 4:
                continue
            nom, prenom, telephone, email = champs
            ok = db.ajouter_contact(nom, prenom, telephone, email)
            if ok:
                migres += 1

    print(f"✅ {migres} contact(s) migré(s) depuis '{FICHIER_CONTACTS}'.")
    return migres


def migrer_admins() -> int:
    """
    Lit admins.txt et insère les admins dans la table admins.
    Ignore les doublons (username déjà présent).
    Retourne le nombre d'admins migrés.
    """
    if not os.path.exists(FICHIER_ADMINS):
        return 0

    import sqlite3
    migres = 0
    with open(FICHIER_ADMINS, "r", encoding="utf-8") as f:
        for ligne in f:
            ligne = ligne.strip()
            if not ligne:
                continue
            champs = ligne.split(SEPARATEUR)
            if len(champs) != 3:
                continue
            username, sel, hash_mdp = champs
            try:
                with db.get_connexion() as conn:
                    conn.execute(
                        "INSERT INTO admins (username, sel, hash_mdp) VALUES (?,?,?)",
                        (username, sel, hash_mdp)
                    )
                migres += 1
                print(f"  → Admin '{username}' migré.")
            except sqlite3.IntegrityError:
                print(f"  ⚠ Admin '{username}' déjà présent, ignoré.")

    print(f"✅ {migres} admin(s) migré(s) depuis '{FICHIER_ADMINS}'.")
    return migres


def migrer_tout() -> None:
    """
    Point d'entrée principal.
    Migrate contacts + admins si les fichiers anciens existent.
    """
    besoin = os.path.exists(FICHIER_CONTACTS) or os.path.exists(FICHIER_ADMINS)
    if not besoin:
        return

    print("🔄 Anciens fichiers détectés — migration vers SQLite...")
    db.initialiser_db()

    nc = migrer_contacts()
    na = migrer_admins()

    if nc + na > 0:
        print(f"✅ Migration terminée : {nc} contact(s) + {na} admin(s).")
    else:
        print("ℹ️  Rien à migrer (données déjà présentes ou fichiers vides).")
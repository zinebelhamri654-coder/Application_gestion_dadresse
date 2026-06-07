"""
address_book_sqlite.py — Partie 5
───────────────────────────────────
Version SQLite de AddressBook.
Même interface que address_book.py (Partie 2) → main.py ne change PAS.

Remplace :  address_book.py  (fichier texte)
Par      :  address_book_sqlite.py  (SQLite via database.py)
"""

import database as db
from contact import Contact


class AddressBook:
    """
    Carnet d'adresses — stockage SQLite.
    Interface identique à la version fichier texte.
    """

    def __init__(self):
        db.initialiser_db()
        db.initialiser_admin_par_defaut()

    def ajouter(self, contact: Contact) -> bool:
        return db.ajouter_contact(
            contact.nom, contact.prenom,
            contact.telephone, contact.email
        )

    def supprimer(self, email: str) -> bool:
        return db.supprimer_contact(email)

    def tous(self) -> list[Contact]:
        rows = db.tous_les_contacts()
        return [Contact(r["nom"], r["prenom"], r["telephone"], r["email"])
                for r in rows]

    def rechercher(self, terme: str) -> list[Contact]:
        rows = db.rechercher_contacts(terme)
        return [Contact(r["nom"], r["prenom"], r["telephone"], r["email"])
                for r in rows]

    def nombre_contacts(self) -> int:
        return db.nombre_contacts()

    def exporter_csv(self, chemin="contacts_export.csv") -> int:
        return db.exporter_csv(chemin)
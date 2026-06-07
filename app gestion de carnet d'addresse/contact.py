"""
contact.py
──────────
Définit la classe Contact avec validations complètes.

Champs :
  - nom       : lettres et espaces uniquement (pas de chiffres)
  - prenom    : lettres et espaces uniquement (pas de chiffres)
  - telephone : exactement 10 chiffres
  - email     : format valide (ex: nom@domaine.com)
"""

import re


class Contact:
    """Représente une personne dans le carnet d'adresses."""

    def __init__(self, nom: str, prenom: str, telephone: str, email: str):
        """
        Constructeur : initialise les 4 champs du contact.
        Les données sont supposées déjà validées avant d'arriver ici.
        """
        # On stocke nom et prénom en Title Case (1ère lettre majuscule)
        self.nom       = nom.strip().title()
        self.prenom    = prenom.strip().title()
        self.telephone = telephone.strip()
        self.email     = email.strip().lower()

    # ──────────────────────────────────────────────
    # Méthodes de validation (statiques)
    # ──────────────────────────────────────────────

    @staticmethod
    def valider_nom(valeur: str) -> tuple[bool, str]:
        """
        Valide un nom ou prénom.
        Règles :
          - Non vide
          - Lettres, espaces, tirets et apostrophes uniquement
          - Aucun chiffre autorisé
        Retourne (True, "") si valide, (False, "message d'erreur") sinon.
        """
        valeur = valeur.strip()
        if not valeur:
            return False, "❌ Ce champ ne peut pas être vide."
        if re.search(r'\d', valeur):
            return False, "❌ Les chiffres ne sont pas autorisés dans ce champ."
        if not re.match(r"^[A-Za-zÀ-ÿ\s\-']+$", valeur):
            return False, "❌ Caractères invalides. Utilisez uniquement des lettres."
        if len(valeur) < 2:
            return False, "❌ Trop court. Minimum 2 caractères."
        return True, ""

    @staticmethod
    def valider_telephone(valeur: str) -> tuple[bool, str]:
        """
        Valide un numéro de téléphone.
        Règles :
          - Exactement 10 chiffres
          - Aucun espace, tiret ou lettre accepté
        """
        valeur = valeur.strip()
        if not valeur:
            return False, "❌ Le numéro de téléphone ne peut pas être vide."
        if not valeur.isdigit():
            return False, "❌ Le téléphone doit contenir uniquement des chiffres (pas d'espaces ni de tirets)."
        if len(valeur) != 10:
            return False, f"❌ Le téléphone doit contenir exactement 10 chiffres (vous avez saisi {len(valeur)})."
        return True, ""

    @staticmethod
    def valider_email(valeur: str) -> tuple[bool, str]:
        """
        Valide une adresse email.
        Règles :
          - Non vide
          - Doit contenir @ et un domaine avec extension
          - Format : nom@domaine.ext
          - Pas de majuscules (on les convertit automatiquement)
        """
        valeur = valeur.strip()
        if not valeur:
            return False, "❌ L'adresse email ne peut pas être vide."
        if "@" not in valeur:
            return False, "❌ L'email doit contenir le symbole '@'."
        pattern = r'^[\w\.\-\+]+@[\w\-]+\.[a-zA-Z]{2,}$'
        if not re.match(pattern, valeur):
            return False, "❌ Format invalide. Exemple correct : prenom.nom@domaine.com"
        return True, ""

    # ──────────────────────────────────────────────
    # Affichage
    # ──────────────────────────────────────────────

    def __str__(self) -> str:
        return (
            f"  Nom       : {self.nom}\n"
            f"  Prénom    : {self.prenom}\n"
            f"  Téléphone : {self.telephone}\n"
            f"  Email     : {self.email}"
        )

    def __repr__(self) -> str:
        return (f"Contact(nom='{self.nom}', prenom='{self.prenom}', "
                f"telephone='{self.telephone}', email='{self.email}')")
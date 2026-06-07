"""
address_book.py  —  Partie 2
─────────────────────────────
La classe AddressBook stocke maintenant les contacts dans un FICHIER TEXTE
au lieu d'une liste Python en mémoire.

Format du fichier contacts.txt :
  Chaque contact occupe UNE SEULE ligne, les 4 champs séparés par | :
  NOM|PRENOM|TELEPHONE|EMAIL

  Exemple :
    Dupont|Jean|0612345678|jean.dupont@email.com
    Martin|Sophie|0698765432|sophie.martin@email.com

Pourquoi un fichier plutôt qu'une liste ?
─────────────────────────────────────────
  • Liste Python  → données en MÉMOIRE RAM → perdues à la fermeture du programme
  • Fichier texte → données sur le DISQUE  → persistent entre les exécutions
"""

from contact import Contact

SEPARATEUR = "|"       # caractère qui sépare les champs dans le fichier
NB_CHAMPS  = 4         # nom, prenom, telephone, email


class AddressBook:
    """
    Carnet d'adresses — stockage persistant dans un fichier texte.

    Toutes les opérations (ajout, suppression, affichage) passent
    directement par le fichier : il n'y a JAMAIS de liste en mémoire.
    """

    def __init__(self, fichier: str = "contacts.txt"):
        """
        Paramètre
        ---------
        fichier : chemin vers le fichier texte de stockage.
                  Créé automatiquement s'il n'existe pas.
        """
        self.fichier = fichier
        self._initialiser_fichier()

    # ──────────────────────────────────────────────
    # Gestion du fichier (privé)
    # ──────────────────────────────────────────────

    def _initialiser_fichier(self) -> None:
        """Crée le fichier s'il n'existe pas encore."""
        try:
            open(self.fichier, "x").close()   # "x" = crée uniquement si absent
            print(f"📁 Fichier '{self.fichier}' créé.")
        except FileExistsError:
            pass   # fichier déjà présent → rien à faire

    def _lire_tous(self) -> list[Contact]:
        """
        LIT le fichier et retourne une liste d'objets Contact.

        Chaque ligne → split("|") → 4 champs → Contact(...)
        Les lignes vides ou mal formées sont ignorées silencieusement.
        """
        contacts = []
        with open(self.fichier, "r", encoding="utf-8") as f:
            for ligne in f:
                ligne = ligne.strip()
                if not ligne:
                    continue                    # ignore les lignes vides
                champs = ligne.split(SEPARATEUR)
                if len(champs) != NB_CHAMPS:
                    continue                    # ignore les lignes corrompues
                nom, prenom, telephone, email = champs
                contacts.append(Contact(nom, prenom, telephone, email))
        return contacts

    def _ecrire_tous(self, contacts: list[Contact]) -> None:
        """
        ÉCRIT toute la liste dans le fichier (écrase le contenu précédent).

        On reconstruit le fichier complet à chaque modification.
        C'est la méthode la plus simple et la plus sûre pour un fichier texte.
        """
        with open(self.fichier, "w", encoding="utf-8") as f:
            for c in contacts:
                ligne = SEPARATEUR.join([c.nom, c.prenom, c.telephone, c.email])
                f.write(ligne + "\n")

    # ──────────────────────────────────────────────
    # Ajouter
    # ──────────────────────────────────────────────

    def ajouter(self, contact: Contact) -> bool:
        """
        Ajoute un contact dans le fichier.

        Étapes :
          1. Lire tous les contacts existants depuis le fichier
          2. Vérifier si l'email existe déjà (anti-doublon)
          3. Si OK → ajouter le nouveau contact et réécrire le fichier
        """
        contacts = self._lire_tous()

        # ── Vérification doublon ──
        for c in contacts:
            if c.email.lower() == contact.email.lower():
                print(f"⚠️  Un contact avec l'email '{contact.email}' existe déjà.")
                return False

        # ── Écriture dans le fichier (mode ajout) ──
        with open(self.fichier, "a", encoding="utf-8") as f:
            ligne = SEPARATEUR.join([
                contact.nom, contact.prenom,
                contact.telephone, contact.email
            ])
            f.write(ligne + "\n")

        print(f"✅ Contact '{contact.prenom} {contact.nom}' ajouté et sauvegardé.")
        return True

    # ──────────────────────────────────────────────
    # Supprimer
    # ──────────────────────────────────────────────

    def supprimer(self, nom: str) -> bool:
        """
        Supprime un contact par nom ou prénom.

        Étapes :
          1. Lire tous les contacts
          2. Filtrer : garder tous sauf celui à supprimer
          3. Réécrire le fichier sans le contact supprimé
        """
        contacts = self._lire_tous()
        contacts_filtres = []
        contact_supprime = None

        for c in contacts:
            if c.nom.lower() == nom.lower() or c.prenom.lower() == nom.lower():
                contact_supprime = c      # on mémorise pour afficher le message
            else:
                contacts_filtres.append(c)

        if contact_supprime is None:
            print(f"❌ Aucun contact trouvé avec le nom '{nom}'.")
            return False

        # ── Réécriture du fichier sans le contact supprimé ──
        self._ecrire_tous(contacts_filtres)
        print(f"🗑️  Contact '{contact_supprime.prenom} {contact_supprime.nom}' supprimé et fichier mis à jour.")
        return True

    # ──────────────────────────────────────────────
    # Afficher
    # ──────────────────────────────────────────────

    def afficher_tous(self) -> None:
        """
        Lit les contacts depuis le fichier et les affiche
        triés par ordre alphabétique (sur le nom).
        """
        contacts = self._lire_tous()

        if not contacts:
            print("📭 Le carnet est vide.")
            return

        contacts_tries = sorted(contacts, key=lambda c: c.nom.lower())
        print(f"\n📒 Carnet d'adresses ({len(contacts_tries)} contact(s)) :\n")
        print("─" * 45)
        for i, c in enumerate(contacts_tries, start=1):
            print(f"[{i}]")
            print(c)
            print("─" * 45)

    # ──────────────────────────────────────────────
    # Utilitaires
    # ──────────────────────────────────────────────

    def nombre_contacts(self) -> int:
        """Retourne le nombre de contacts dans le fichier."""
        return len(self._lire_tous())

    def tous(self) -> list:
        """Retourne tous les contacts triés alphabétiquement (utilisé par l'interface graphique)."""
        return sorted(self._lire_tous(), key=lambda c: c.nom.lower())
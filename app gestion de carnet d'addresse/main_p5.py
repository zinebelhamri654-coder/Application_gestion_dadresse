"""
main_p5.py — Point d'entrée Partie 5
──────────────────────────────────────
1. Migration automatique contacts.txt + admins.txt → SQLite (si existent)
2. Login SQLite
3. App principale SQLite

C'est CE fichier qu'il faut exécuter : python main_p5.py
"""

import database as db
import migrate
from auth_sqlite import FenetreLogin
from main_sqlite import App


def lancer_app():
    app = App()
    app.mainloop()


if __name__ == "__main__":
    # ── Étape 1 : initialiser la DB ──
    db.initialiser_db()

    # ── Étape 2 : migration automatique si anciens fichiers présents ──
    migrate.migrer_tout()

    # ── Étape 3 : admin par défaut si aucun admin ──
    db.initialiser_admin_par_defaut()

    # ── Étape 4 : lancer le login ──
    login = FenetreLogin(callback_succes=lancer_app)
    login.mainloop()
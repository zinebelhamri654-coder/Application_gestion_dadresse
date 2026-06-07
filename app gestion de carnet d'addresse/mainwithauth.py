"""
main_with_auth.py — Point d'entrée avec authentification
─────────────────────────────────────────────────────────
Lance d'abord la fenêtre de login.
Si connexion réussie → ouvre l'App principale.
"""

from auth import FenetreLogin
from main import App   # main.py redesigné (Partie 3)


def lancer_app():
    """Callback appelé après login réussi — ouvre le carnet."""
    app = App()
    app.mainloop()


if __name__ == "__main__":
    login = FenetreLogin(callback_succes=lancer_app)
    login.mainloop()
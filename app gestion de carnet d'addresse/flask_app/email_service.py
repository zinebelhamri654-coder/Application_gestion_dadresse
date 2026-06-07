"""
email_service.py — Partie 7
Ouvre Gmail directement dans le navigateur (comme wa.me pour WhatsApp)
Pas besoin de mot de passe ou SMTP !
"""

import urllib.parse


def envoyer_email(destinataire: str, sujet: str, corps: str) -> tuple[bool, str]:
    """
    Génère un lien Gmail pour ouvrir la fenêtre de composition.
    Redirige l'utilisateur vers Gmail avec les champs pré-remplis.
    """
    try:
        sujet_encode = urllib.parse.quote(sujet)
        corps_encode  = urllib.parse.quote(corps)

        lien = f"https://mail.google.com/mail/?view=cm&to={destinataire}&su={sujet_encode}&body={corps_encode}"

        return True, lien
    except Exception as e:
        return False, f"Erreur : {e}"
"""
whatsapp_service.py — Partie 7
Envoi WhatsApp via lien wa.me (fonctionne dans Flask)
Pas besoin de pywhatkit !
"""

import urllib.parse


def envoyer_whatsapp(numero: str, message: str) -> tuple[bool, str]:
    """
    Génère un lien wa.me pour envoyer un message WhatsApp.
    Le numéro doit être au format international : +212XXXXXXXXX
    Retourne (True, lien_whatsapp) pour rediriger l'utilisateur.
    """
    try:
        # Nettoyer le numéro
        numero_clean = numero.replace(" ", "").replace("-", "")
        if numero_clean.startswith("0"):
            numero_clean = "+212" + numero_clean[1:]
        # Enlever le + pour wa.me
        numero_wa = numero_clean.replace("+", "")

        message_encode = urllib.parse.quote(message)
        lien = f"https://wa.me/{numero_wa}?text={message_encode}"

        return True, lien
    except Exception as e:
        return False, f"Erreur : {e}"
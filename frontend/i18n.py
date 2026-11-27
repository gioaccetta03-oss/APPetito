# -*- coding: utf-8 -*-
"""One translation dictionary, one `t()` helper.

English is complete. French and Italian cover navigation, the Welcome page,
and the app's main buttons/labels, per the brief -- not every string in the
app. Add a key here (and to every language's dict) rather than hardcoding
new user-facing text elsewhere.
"""
import streamlit as st

STRINGS = {
    "en": {
        "app_name": "APPetito",
        "logo_tagline": "expiring food, lasting friendship.",
        "tagline": "A data-driven matching platform that measures its environmental impact.",
        "nav_feed": "Feed",
        "nav_map": "Map",
        "nav_messages": "Messages",
        "nav_profile": "Profile",
        "login_title": "Log in",
        "login_email_label": "Student e-mail",
        "login_button": "Log in",
        "logout_button": "Log out",
        "welcome_greeting": "Hi {name}! What do you need today?",
        "welcome_seek_title": "Save me a seat",
        "welcome_seek_caption": "Join a meal or rescue some food near you.",
        "welcome_offer_title": "I'll set the table",
        "welcome_offer_caption": "Host a meal or give away food you won't eat.",
        "food": "Food",
        "meal": "Meal",
        "community_impact": "Community impact so far",
        "switch_seek_offer": "APPetito -- switch Seek/Offer",
        "back": "Back",
        "request": "Request",
        "accept": "Accept",
        "decline": "Decline",
        "mark_done": "Mark as done",
        "post_it": "Post it!",
        "settings": "Settings",
        "post_detail_title": "Offer details",
    },
    "fr": {
        "app_name": "APPetito",
        "logo_tagline": "nourriture qui expire, amitie qui dure.",
        "tagline": "Une plateforme de mise en relation basee sur les donnees qui mesure son impact environnemental.",
        "nav_feed": "Fil",
        "nav_map": "Carte",
        "nav_messages": "Messages",
        "nav_profile": "Profil",
        "login_title": "Connexion",
        "login_email_label": "E-mail etudiant",
        "login_button": "Se connecter",
        "logout_button": "Se deconnecter",
        "welcome_greeting": "Salut {name} ! De quoi as-tu besoin aujourd'hui ?",
        "welcome_seek_title": "Garde-moi une place",
        "welcome_seek_caption": "Rejoins un repas ou recupere de la nourriture pres de toi.",
        "welcome_offer_title": "Je mets la table",
        "welcome_offer_caption": "Organise un repas ou donne la nourriture que tu ne mangeras pas.",
        "food": "Nourriture",
        "meal": "Repas",
        "community_impact": "Impact de la communaute",
        "switch_seek_offer": "APPetito -- changer Chercher/Offrir",
        "back": "Retour",
        "request": "Demander",
        "accept": "Accepter",
        "decline": "Refuser",
        "mark_done": "Marquer comme termine",
        "post_it": "Publier !",
        "settings": "Parametres",
        "post_detail_title": "Details de l'offre",
    },
    "it": {
        "app_name": "APPetito",
        "logo_tagline": "cibo in scadenza, amicizia duratura.",
        "tagline": "Una piattaforma di abbinamento basata sui dati che misura il suo impatto ambientale.",
        "nav_feed": "Bacheca",
        "nav_map": "Mappa",
        "nav_messages": "Messaggi",
        "nav_profile": "Profilo",
        "login_title": "Accedi",
        "login_email_label": "E-mail universitaria",
        "login_button": "Accedi",
        "logout_button": "Esci",
        "welcome_greeting": "Ciao {name}! Di cosa hai bisogno oggi?",
        "welcome_seek_title": "Tienimi un posto",
        "welcome_seek_caption": "Unisciti a un pasto o recupera del cibo vicino a te.",
        "welcome_offer_title": "Apparecchio io",
        "welcome_offer_caption": "Organizza un pasto o regala il cibo che non mangerai.",
        "food": "Cibo",
        "meal": "Pasto",
        "community_impact": "Impatto della comunita finora",
        "switch_seek_offer": "APPetito -- cambia Cerca/Offri",
        "back": "Indietro",
        "request": "Richiedi",
        "accept": "Accetta",
        "decline": "Rifiuta",
        "mark_done": "Segna come fatto",
        "post_it": "Pubblica!",
        "settings": "Impostazioni",
        "post_detail_title": "Dettagli dell'offerta",
    },
}

DEFAULT_LANGUAGE = "en"
LANGUAGE_LABELS = {"en": "English", "fr": "Francais", "it": "Italiano"}


def current_language():
    return st.session_state.get("language", DEFAULT_LANGUAGE)


def t(key, **kwargs):
    """Look up `key` in the current language, falling back to English, then
    to the key itself so a missing translation never crashes the page."""
    lang = current_language()
    text = STRINGS.get(lang, {}).get(key) or STRINGS[DEFAULT_LANGUAGE].get(key, key)
    return text.format(**kwargs) if kwargs else text

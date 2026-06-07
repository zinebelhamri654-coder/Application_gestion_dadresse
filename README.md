Application de Gestion d'Adresses

Une application développée en Python permettant la gestion des contacts à travers une interface conviviale. Le projet propose l'ajout, la modification, la suppression et la recherche de contacts, avec stockage des données dans une base SQLite.

 Fonctionnalités

* Ajouter un nouveau contact
* Modifier les informations d'un contact
* Supprimer un contact
* Rechercher un contact
* Authentification des utilisateurs
* Stockage des données avec SQLite
* Interface Web développée avec Flask
* Gestion des messages WhatsApp et e-mails

 Technologies Utilisées

* Python 3
* Flask
* SQLite
* HTML5
* CSS3
* Git & GitHub

 Structure du Projet

```text
Application_gestion_dadresse/
│
├── flask_app/
│   ├── templates/
│   ├── app.py
│   ├── database.py
│   ├── email_service.py
│   └── whatsapp_service.py
│
├── address_book.py
├── auth.py
├── contact.py
├── database.py
├── main.py
├── carnet.db
└── README.md
```

⚙️ Installation

1. Cloner le dépôt :

```bash
git clone https://github.com/USERNAME/Application_gestion_dadresse.git
```

2. Accéder au dossier :

```bash
cd Application_gestion_dadresse
```

3. Installer les dépendances :

```bash
pip install -r requirements.txt
```

4. Lancer l'application :

```bash
python main.py
```

ou

```bash
python flask_app/app.py
```

 Aperçu

Cette application permet de gérer efficacement un carnet d'adresses numérique en centralisant les informations des contacts dans une base de données sécurisée.

 Auteur

El-ouahaby oumaima /el hamri zineb /hanane haibi

Master IASDO – Intelligence Artificielle et Systèmes de Décision Optimale

GitHub : https://github.com/zinebelhamri654-coder
Github :https://github.com/elouahabyoumaima

Ce projet est destiné à un usage académique et pédagogique.

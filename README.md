# Glasse - Système de Gestion des Ventes de Glace

Application web Django pour la gestion des ventes de glace, des utilisateurs, des entités et des demandeurs.

---

## Technologies

- Python 3.x
- Django
- MySQL (via XAMPP)
- HTML / CSS / JavaScript (templates Django)

---

## Structure du projet

```
stage/
├── manage.py
├── stage/                  # Configuration Django
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
└── glasse/                 # Application principale
    ├── models.py
    ├── views.py
    ├── urls.py
    ├── forms.py
    ├── templates/
    │   ├── login.html
    │   ├── dashboard.html
    │   ├── dashboard_vente.html
    │   ├── creer_vente.html
    │   ├── vente_succes.html
    │   ├── gestion_utilisateurs.html
    │   ├── gestion_demandeurs.html
    │   ├── parametrage.html
    │   └── confirm_cancel_vente.html
    ├── static/
    │   └── image/
    └── migrations/
```

---

## Modèles de données

- `CustomUser` — Utilisateur personnalisé avec rôles : `admin`, `agent`, `caissier`. Connexion par email.
- `Entite` — Entité commerciale avec code, nom, ville et prix unitaire.
- `Demandeur` — Personne physique de type `vendeur` ou `acheteur`, identifiée par CIN.
- `Vente` — Transaction de vente de glace liée à un demandeur, avec quantité en grammes et prix calculé automatiquement.

---

## Prérequis

- Python 3.8+
- XAMPP (MySQL sur le port 3306)
- pip

---

## Installation

**1. Cloner le projet**
```bash
git clone <url-du-repo>
cd stage
```

**2. Créer et activer l'environnement virtuel**
```bash
python -m venv env
# Windows
env\Scripts\activate
```

**3. Installer les dépendances**
```bash
pip install django mysqlclient
```

**4. Configurer la base de données**

Démarrer XAMPP et créer la base de données MySQL :
```sql
CREATE DATABASE glasse_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

Les paramètres de connexion dans `stage/settings.py` :
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'glasse_db',
        'USER': 'root',
        'PASSWORD': '',
        'HOST': 'localhost',
        'PORT': '3306',
    }
}
```

**5. Appliquer les migrations**
```bash
python manage.py migrate
```

**6. Créer un superutilisateur**
```bash
python manage.py createsuperuser
```

**7. Lancer le serveur**
```bash
python manage.py runserver
```

L'application est accessible sur `http://127.0.0.1:8000/`

---

## Fonctionnalités

- Authentification par email avec option "Se souvenir de moi"
- Gestion des utilisateurs (ajout, suppression, activation/désactivation, modification de rôle)
- Paramétrage des entités (CRUD complet + export CSV)
- Gestion des demandeurs (vendeurs / acheteurs)
- Création et annulation de ventes avec calcul automatique du prix total
- Dashboard avec statistiques des ventes
- Export CSV des entités

---

## Rôles utilisateurs

| Rôle     | Description                        |
|----------|------------------------------------|
| admin    | Accès complet à toutes les fonctions |
| agent    | Gestion des demandeurs et entités  |
| caissier | Création et suivi des ventes       |

---

## Variables d'environnement (production)

Avant de déployer, modifier dans `settings.py` :
```python
SECRET_KEY = '<clé-secrète-sécurisée>'
DEBUG = False
ALLOWED_HOSTS = ['votre-domaine.com']
```

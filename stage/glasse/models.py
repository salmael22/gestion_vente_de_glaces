# glasse/models.py

from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings # Pour settings.AUTH_USER_MODEL

# 1. Modèle CustomUser
class CustomUser(AbstractUser):
    """Modèle utilisateur personnalisé pour la base de données glasse"""
    ROLE_CHOICES = [
        ('admin', 'Administrateur'),
        ('agent', 'Agent'),
        ('caissier', 'Caissier'),
    ]
    
    # Redéfinissez first_name, last_name, email si vous voulez des verbose_name ou unique=True
    # Sinon, ils sont déjà dans AbstractUser et vous pouvez les laisser si les defaults vous conviennent.
    # Pour 'email', il est important de le rendre unique et de le définir comme USERNAME_FIELD
    first_name = models.CharField(max_length=50, verbose_name="Prénom", blank=True) # Ajout de blank=True pour être compatible avec AbstractUser
    last_name = models.CharField(max_length=50, verbose_name="Nom", blank=True)   # Ajout de blank=True
    email = models.EmailField(unique=True, verbose_name="Email")
    
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='caissier', verbose_name="Rôle")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Date de création")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Date de modification")
    
    USERNAME_FIELD = 'email' # L'email sera utilisé pour la connexion
    REQUIRED_FIELDS = ['username', 'first_name', 'last_name'] # Ces champs seront demandés lors de la création d'un superuser, en plus de USERNAME_FIELD et password

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.email})"

    class Meta:
        db_table = 'glasse_users' # Nom de la table dans la base de données
        verbose_name = "Utilisateur"
        verbose_name_plural = "Utilisateurs"


# 2. Modèle Entite
class Entite(models.Model):
    code_entite = models.CharField(max_length=100, unique=True) # Ajout de unique=True si le code doit être unique
    nom_entite = models.CharField(max_length=255)
    ville = models.CharField(max_length=100)
    prix_unitaire = models.DecimalField(max_digits=10, decimal_places=2)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='entites_creees', # Ajout d'un related_name pour éviter les conflits
        verbose_name="Créé par"
    )
    active = models.BooleanField(default=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.nom_entite
    
    class Meta:
        verbose_name = "Entité"
        verbose_name_plural = "Entités"
        ordering = ['nom_entite']


# 3. Modèle Demandeur (version consolidée et finale)
class Demandeur(models.Model):
    TYPE_CHOICES = [
        ('vendeur', 'Vendeur'),
        ('acheteur', 'Acheteur'),
    ]
    
    code = models.CharField(max_length=20, unique=True)
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    telephone = models.CharField(max_length=20, blank=True, null=True) # Optionnel: blank/null si le tel n'est pas toujours requis
    cin = models.CharField(max_length=20, unique=True)
    type_demandeur = models.CharField(max_length=10, choices=TYPE_CHOICES, default='acheteur') # J'ai choisi 'acheteur' comme default basé sur votre premier Demandeur
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Demandeur"
        verbose_name_plural = "Demandeurs"
        ordering = ['nom', 'prenom'] # Trie par nom, puis prénom

    def __str__(self):
        return f"{self.nom} {self.prenom} ({self.get_type_demandeur_display()})"
    
    @property
    def nom_complet(self):
        return f"{self.prenom} {self.nom}"


# 4. Modèle Vente
class Vente(models.Model):
    """Représente une transaction unique de vente de glace."""
    demandeur = models.ForeignKey(Demandeur, on_delete=models.PROTECT, verbose_name="Demandeur", related_name='ventes_acheteurs') # related_name clair
    
    quantite_grammes = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Quantité (grammes)")
    prix_par_gramme = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Prix par gramme")
    prix_total_paye = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Prix Total Payé")
    date_vente = models.DateTimeField(auto_now_add=True, verbose_name="Date de Vente")
    enregistre_par = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='ventes_enregistrees_par', # related_name clair pour l'utilisateur
        verbose_name="Enregistré par"
    )

    
    class Meta:
        verbose_name = "Vente de Glace"
        verbose_name_plural = "Ventes de Glace"
        ordering = ['-date_vente'] # Trie par date de vente la plus récente

    def __str__(self):
        # Vérifiez si le demandeur existe avant d'accéder à nom_complet
        demandeur_info = self.demandeur.nom_complet if self.demandeur else "Demandeur inconnu"
        return f"Vente #{self.id} - {demandeur_info} - {self.prix_total_paye} DHS"
    
    def save(self, *args, **kwargs):
        # Calcule le prix_total_paye avant de sauvegarder si non défini ou si les composants sont mis à jour
        if self.quantite_grammes and self.prix_par_gramme and (self.prix_total_paye is None or self.prix_total_paye == 0):
            self.prix_total_paye = self.quantite_grammes * self.prix_par_gramme
        super().save(*args, **kwargs)
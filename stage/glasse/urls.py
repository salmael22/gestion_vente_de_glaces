from django.urls import path
from . import views
from .views import VenteCreateView, vente_succes_view, obtenir_details_demandeur

from .views import dashboard_ventes


urlpatterns = [
    # Pages principales
    path('', views.login_view, name='home'),
    path('login/', views.login_view, name='login'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('logout/', views.logout_user, name='logout'),
    path('test-db/', views.test_db_connection, name='test_db'),
    
    # Authentification
    path('register/', views.register_user, name='register'),
    path('login-user/', views.login_user, name='login_user'),
    
    # Gestion des utilisateurs
    path('gestion-utilisateurs/', views.gestion_utilisateurs_view, name='gestion_utilisateurs'),
    path('api/utilisateurs/ajouter/', views.ajouter_utilisateur, name='ajouter_utilisateur'),
    path('api/utilisateurs/<int:user_id>/supprimer/', views.supprimer_utilisateur, name='supprimer_utilisateur'),
    path('api/utilisateurs/<int:user_id>/toggle/', views.toggle_utilisateur, name='toggle_utilisateur'),
    path('api/utilisateurs/<int:user_id>/modifier/', views.modifier_utilisateur, name='modifier_utilisateur'),
    
    # Paramétrage et entités
    path('parametrage/', views.parametrage_view, name='parametrage'),
    path('api/entites/ajouter/', views.ajouter_entite, name='ajouter_entite'),
    path('api/entites/supprimer/<int:entite_id>/', views.supprimer_entite, name='supprimer_entite'),
    path('api/entites/rechercher/', views.rechercher_entites, name='rechercher_entites'),
    path('api/entites/exporter/', views.exporter_entites, name='exporter_entites'),
    path('api/entites/modifier/<int:entite_id>/', views.modifier_entite, name='modifier_entite'),
 path('demander/', views.gestion_demandeurs, name='gestion_demandeurs'),
    path('modifier/<int:demandeur_id>/', views.modifier_demandeur, name='modifier_demandeur'),
    path('supprimer/<int:demandeur_id>/', views.supprimer_demandeur, name='supprimer_demandeur'),
    path('toggle/<int:demandeur_id>/', views.toggle_demandeur, name='toggle_demandeur'),
 path('nouvelle-vente/', VenteCreateView.as_view(), name='creer_vente'),
    path('vente-succes/', vente_succes_view, name='vente_succes'),
    path('details-demandeur/', obtenir_details_demandeur, name='obtenir_details_demandeur'),

     path('ventes/', dashboard_ventes, name='dashboard_ventes'),


     
    
      path('annuler/<int:vente_id>/', views.annuler_vente, name='annuler_vente'),
    
]
    


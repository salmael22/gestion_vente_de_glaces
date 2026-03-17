from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib import messages
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods
from django.utils import timezone
from datetime import timedelta
import json
import logging
import csv
from django.core.paginator import Paginator
from django.db.models import Q, Sum
from django.contrib.auth import get_user_model
from .models import CustomUser, Entite

User = get_user_model()
logger = logging.getLogger(__name__)

# ==================== VUES D'AUTHENTIFICATION ====================

def login_view(request):
    """Vue principale pour afficher la page de connexion/inscription"""
    return render(request, 'login.html')

@csrf_exempt
@require_http_methods(["POST"])
def register_user(request):
    """Vue pour enregistrer un nouvel utilisateur dans la base de données"""
    try:
        logger.info(f"Requête d'inscription reçue: {request.method}")
        print(f"🔍 Requête d'inscription: {request.method}")
        
        data = json.loads(request.body)
        print(f"📝 Données reçues: {data}")
        
        first_name = data.get('first_name', '').strip()
        last_name = data.get('last_name', '').strip()
        email = data.get('email', '').strip().lower()
        password = data.get('password', '')
        confirm_password = data.get('confirm_password', '')
        
        # Validation des données
        if not all([first_name, last_name, email, password, confirm_password]):
            missing_fields = []
            if not first_name: missing_fields.append('prénom')
            if not last_name: missing_fields.append('nom')
            if not email: missing_fields.append('email')
            if not password: missing_fields.append('mot de passe')
            if not confirm_password: missing_fields.append('confirmation mot de passe')
            
            error_msg = f"Champs manquants: {', '.join(missing_fields)}"
            print(f"❌ {error_msg}")
            return JsonResponse({
                'success': False,
                'message': error_msg
            })
        
        if password != confirm_password:
            print("❌ Les mots de passe ne correspondent pas")
            return JsonResponse({
                'success': False,
                'message': 'Les mots de passe ne correspondent pas'
            })
        
        if len(password) < 6:
            print("❌ Mot de passe trop court")
            return JsonResponse({
                'success': False,
                'message': 'Le mot de passe doit contenir au moins 6 caractères'
            })
        
        # Vérifier si l'email existe déjà
        if CustomUser.objects.filter(email=email).exists():
            print(f"❌ Email déjà existant: {email}")
            return JsonResponse({
                'success': False,
                'message': 'Un compte avec cet email existe déjà'
            })
        
        # Créer le nouvel utilisateur
        print("🔄 Création de l'utilisateur...")
        try:
            user = CustomUser.objects.create_user(
                username=email,
                email=email,
                password=password,
            
                first_name=first_name,
                last_name=last_name
            )
            
            print(f"✅ Utilisateur créé avec succès:")
            print(f"   - ID: {user.id}")
            print(f"   - Email: {user.email}")
            print(f"   - Nom complet: {user.first_name} {user.last_name}")
            
            return JsonResponse({
                'success': True,
                'message': f'Compte créé avec succès pour {first_name} {last_name}!',
                'user_id': user.id,
                'debug_info': {
                    'user_count': CustomUser.objects.count(),
                    'created_user': {
                        'id': user.id,
                        'email': user.email,
                        'name': f"{user.first_name} {user.last_name}"
                    }
                }
            })
            
        except Exception as create_error:
            print(f"❌ Erreur lors de la création: {create_error}")
            logger.error(f"Erreur création utilisateur: {create_error}")
            return JsonResponse({
                'success': False,
                'message': f'Erreur lors de la création du compte: {str(create_error)}'
            })
        
    except json.JSONDecodeError as json_error:
        print(f"❌ Erreur JSON: {json_error}")
        return JsonResponse({
            'success': False,
            'message': 'Données JSON invalides'
        })
    except Exception as e:
        print(f"❌ Erreur générale: {e}")
        logger.error(f"Erreur générale inscription: {e}")
        return JsonResponse({
            'success': False,
            'message': f'Erreur serveur: {str(e)}'
        })

@csrf_exempt
@require_http_methods(["POST"])
def login_user(request):
    """Vue pour connecter un utilisateur"""
    try:
        print(f"🔍 Tentative de connexion")
        
        data = json.loads(request.body)
        
        email = data.get('email', '').strip().lower()
        password = data.get('password', '')
        remember_me = data.get('remember_me', False)
        
        print(f"📝 Données de connexion: {email}, remember_me: {remember_me}")
        
        if not email or not password:
            return JsonResponse({
                'success': False,
                'message': 'Email et mot de passe requis'
            })
        
        user = authenticate(request, username=email, password=password)
        
        if user is not None:
            login(request, user)
            
            if not remember_me:
                request.session.set_expiry(0)
            else:
                request.session.set_expiry(1209600)
            
            print(f"✅ Connexion réussie pour: {user.email}")
            
            return JsonResponse({
                'success': True,
                'message': f'Bienvenue {user.first_name}!',
                'redirect_url': '/dashboard/'
            })
        else:
            print(f"❌ Échec de l'authentification pour: {email}")
            return JsonResponse({
                'success': False,
                'message': 'Email ou mot de passe incorrect'
            })
            
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'message': 'Données JSON invalides'
        })
    except Exception as e:
        print(f"❌ Erreur de connexion: {e}")
        return JsonResponse({
            'success': False,
            'message': f'Erreur: {str(e)}'
        })


def dashboard(request):
    """Page dashboard après connexion"""
    return render(request, 'dashboard.html', {
        'user': request.user
    })

def logout_user(request):
    """Déconnexion"""
    logout(request)
    return redirect('login')

def test_db_connection(request):
    """Vue pour tester la connexion à la base de données"""
    try:
        from django.db import connection
        cursor = connection.cursor()
        cursor.execute("SELECT 1")
        
        user_count = CustomUser.objects.count()
        users = CustomUser.objects.all().order_by('-date_joined')[:10]
        
        return JsonResponse({
            'success': True,
            'message': 'Connexion à la base de données OK',
            'user_count': user_count,
            'database_name': connection.settings_dict['NAME'],
            'users': [
                {
                    'id': user.id,
                    'email': user.email,
                    'first_name': user.first_name,
                    'last_name': user.last_name,
                    'created_at': user.date_joined.strftime('%Y-%m-%d %H:%M:%S')
                } for user in users
            ]
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': f'Erreur de base de données: {str(e)}'
        })

# ==================== GESTION DES UTILISATEURS ====================

@login_required
def gestion_utilisateurs_view(request):
    users = User.objects.all()
    total_users = users.count()
    active_users = users.filter(is_active=True).count()
    inactive_users = total_users - active_users
    
    week_ago = timezone.now() - timedelta(days=7)
    if hasattr(User, 'created_at'):
        new_users = users.filter(created_at__gte=week_ago).count()
    else:
        new_users = users.filter(date_joined__gte=week_ago).count()
    
    stats_by_role = {}
    if hasattr(User, 'role'):
        stats_by_role = {
            'caissier': users.filter(role='caissier').count(),
            'agent': users.filter(role='agent').count(),
            'admin': users.filter(role='admin').count(),
        }
    else:
        stats_by_role = {
            'caissier': 0,
            'agent': 0,
            'admin': users.filter(is_staff=True).count(),
        }
    
    context = {
        'users': users,
        'total_users': total_users,
        'active_users': active_users,
        'inactive_users': inactive_users,
        'new_users': new_users,
        'stats_by_role': stats_by_role,
    }
    return render(request, 'gestion_utilisateurs.html', context)

@csrf_exempt
@login_required
@require_http_methods(["DELETE"])
def supprimer_utilisateur(request, user_id):
    """API pour supprimer un utilisateur"""
    try:
        user = get_object_or_404(User, id=user_id)
        
        if user.id == request.user.id:
            return JsonResponse({
                'success': False,
                'message': 'Vous ne pouvez pas supprimer votre propre compte'
            }, status=400)
        
        if user.is_superuser and not request.user.is_superuser:
            return JsonResponse({
                'success': False,
                'message': 'Vous n\'avez pas les permissions pour supprimer cet utilisateur'
            }, status=403)
        
        user_name = f"{user.first_name} {user.last_name}"
        user_email = user.email
        user.delete()
        
        logger.info(f"Utilisateur supprimé par {request.user.email}: {user_email}")
        
        return JsonResponse({
            'success': True,
            'message': f'Utilisateur "{user_name}" supprimé avec succès'
        })
        
    except Exception as e:
        logger.error(f"Erreur lors de la suppression: {e}")
        return JsonResponse({
            'success': False,
            'message': f'Erreur serveur: {str(e)}'
        }, status=500)

@csrf_exempt

@require_http_methods(["POST"])
def toggle_utilisateur(request, user_id):
    """API pour activer/désactiver un utilisateur"""
    try:
        user = get_object_or_404(User, id=user_id)
        
        if user.id == request.user.id:
            return JsonResponse({
                'success': False,
                'message': 'Vous ne pouvez pas désactiver votre propre compte'
            }, status=400)
        
        user.is_active = not user.is_active
        user.save()
        
        status_text = "activé" if user.is_active else "désactivé"
        logger.info(f"Utilisateur {status_text} par {request.user.email}: {user.email}")
        
        return JsonResponse({
            'success': True,
            'message': f'Utilisateur "{user.first_name} {user.last_name}" {status_text} avec succès',
            'new_status': user.is_active
        })
        
    except Exception as e:
        logger.error(f"Erreur lors du changement de statut: {e}")
        return JsonResponse({
            'success': False,
            'message': f'Erreur serveur: {str(e)}'
        }, status=500)

@csrf_exempt

@require_http_methods(["POST"])
def ajouter_utilisateur(request):
    """API pour ajouter un nouvel utilisateur"""
    try:
        data = json.loads(request.body)
        
        first_name = data.get('first_name', '').strip()
        last_name = data.get('last_name', '').strip()
        email = data.get('email', '').strip().lower()
        password = data.get('password', '')
        role = data.get('role', '')
        is_active = data.get('is_active', True)
        
        if not all([first_name, last_name, email, password, role]):
            return JsonResponse({
                'success': False,
                'message': 'Tous les champs sont requis'
            }, status=400)
        
        if len(password) < 6:
            return JsonResponse({
                'success': False,
                'message': 'Le mot de passe doit contenir au moins 6 caractères'
            }, status=400)
        
        if User.objects.filter(email=email).exists():
            return JsonResponse({
                'success': False,
                'message': 'Un utilisateur avec cet email existe déjà'
            }, status=400)
        
        user = User.objects.create_user(
            username=email,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name,
            is_active=is_active
        )
        
        if hasattr(user, 'role'):
            user.role = role
            user.save()
        
        logger.info(f"Nouvel utilisateur créé par {request.user.email}: {user.email} (rôle: {role})")
        
        return JsonResponse({
            'success': True,
            'message': f'Utilisateur "{first_name} {last_name}" créé avec succès',
            'user_id': user.id
        })
        
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'message': 'Données JSON invalides'
        }, status=400)
    except Exception as e:
        logger.error(f"Erreur lors de la création d'utilisateur: {e}")
        return JsonResponse({
            'success': False,
            'message': f'Erreur serveur: {str(e)}'
        }, status=500)

# ==================== GESTION DES ENTITÉS ====================

@login_required
def parametrage_view(request):
    """Vue pour afficher la page de paramétrage"""
    entites = Entite.objects.filter(active=True, created_by=request.user).order_by('-date_creation')
    
    total_entites = entites.count()
    total_valeur = entites.aggregate(Sum('prix_unitaire'))['prix_unitaire__sum'] or 0
    
    context = {
        'entites': entites,
        'total_entites': total_entites,
        'total_valeur': total_valeur,
    }
    return render(request, 'parametrage.html', context)

@login_required
def ajouter_entite(request):
    """API pour ajouter une nouvelle entité"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            
            code_entite = data.get('codeEntite', '').strip().upper()
            nom_entite = data.get('entite', '').strip()
            ville = data.get('ville', '').strip()
            prix_unitaire = data.get('prixUnitaire')
            
            if not all([code_entite, nom_entite, ville, prix_unitaire]):
                return JsonResponse({
                    'success': False,
                    'message': 'Tous les champs sont requis'
                }, status=400)
            
            if Entite.objects.filter(code_entite=code_entite, created_by=request.user).exists():
                return JsonResponse({
                    'success': False,
                    'message': f'Le code entité "{code_entite}" existe déjà'
                }, status=400)
            
            entite = Entite.objects.create(
                code_entite=code_entite,
                nom_entite=nom_entite,
                ville=ville,
                prix_unitaire=float(prix_unitaire),
                created_by=request.user
            )
            
            return JsonResponse({
                'success': True,
                'message': f'Entité "{nom_entite}" ajoutée avec succès',
                'entite': {
                    'id': entite.id,
                    'code_entite': entite.code_entite,
                    'nom_entite': entite.nom_entite,
                    'ville': entite.ville,
                    'prix_unitaire': float(entite.prix_unitaire),
                    'date_creation': entite.date_creation.strftime('%d/%m/%Y')
                }
            })
            
        except ValueError:
            return JsonResponse({
                'success': False,
                'message': 'Prix unitaire invalide'
            }, status=400)
        except Exception as e:
            return JsonResponse({
                'success': False,
                'message': f'Erreur serveur: {str(e)}'
            }, status=500)
    
    return JsonResponse({'success': False, 'message': 'Méthode non autorisée'}, status=405)

@login_required
def supprimer_entite(request, entite_id):
    """API pour supprimer une entité"""
    if request.method == 'DELETE':
        try:
            entite = Entite.objects.get(id=entite_id, created_by=request.user)
            nom_entite = entite.nom_entite
            entite.delete()
            
            return JsonResponse({
                'success': True,
                'message': f'Entité "{nom_entite}" supprimée avec succès'
            })
        except Entite.DoesNotExist:
            return JsonResponse({
                'success': False,
                'message': 'Entité non trouvée'
            }, status=404)
        except Exception as e:
            return JsonResponse({
                'success': False,
                'message': f'Erreur serveur: {str(e)}'
            }, status=500)
    
    return JsonResponse({'success': False, 'message': 'Méthode non autorisée'}, status=405)

@csrf_exempt
def modifier_entite(request, entite_id):
    if request.method == 'PUT':
        try:
            data = json.loads(request.body)
            
            entite = get_object_or_404(Entite, id=entite_id)
            entite.code_entite = data.get('codeEntite')
            entite.nom_entite = data.get('entite')
            entite.ville = data.get('ville')
            entite.prix_unitaire = float(data.get('prixUnitaire'))
            
            entite.save()
            
            return JsonResponse({
                'success': True,
                'message': 'Entité modifiée avec succès!'
            })
            
        except Exception as e:
            return JsonResponse({
                'success': False,
                'message': f'Erreur lors de la modification: {str(e)}'
            })
    
    return JsonResponse({'success': False, 'message': 'Méthode non autorisée'})

@login_required
def rechercher_entites(request):
    """API pour rechercher des entités"""
    search_term = request.GET.get('q', '').strip()
    
    if search_term:
        entites = Entite.objects.filter(
            Q(code_entite__icontains=search_term) |
            Q(nom_entite__icontains=search_term) |
            Q(ville__icontains=search_term),
            active=True,
            created_by=request.user
        ).order_by('-date_creation')
    else:
        entites = Entite.objects.filter(
            active=True,
            created_by=request.user
        ).order_by('-date_creation')
    
    entites_data = [{
        'id': entite.id,
        'code_entite': entite.code_entite,
        'nom_entite': entite.nom_entite,
        'ville': entite.ville,
        'prix_unitaire': float(entite.prix_unitaire),
        'date_creation': entite.date_creation.strftime('%d/%m/%Y')
    } for entite in entites]
    
    return JsonResponse({
        'success': True,
        'entites': entites_data
    })

@login_required
def exporter_entites(request):
    """Exporter les entités en CSV"""
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="entites.csv"'
    
    writer = csv.writer(response)
    writer.writerow(['Code Entité', 'Nom Entité', 'Ville', 'Prix Unitaire', 'Date Création'])
    
    entites = Entite.objects.filter(active=True, created_by=request.user)
    for entite in entites:
        writer.writerow([
            entite.code_entite,
            entite.nom_entite,
            entite.ville,
            entite.prix_unitaire,
            entite.date_creation.strftime('%d/%m/%Y')
        ])
    
    return response
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib import messages
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods
from django.utils import timezone
from datetime import timedelta
import json
import logging
import csv
from django.core.paginator import Paginator
from django.db.models import Q, Sum
from django.contrib.auth import get_user_model
from .models import CustomUser, Entite

User = get_user_model()
logger = logging.getLogger(__name__)

# ==================== VUES D'AUTHENTIFICATION ====================

def login_view(request):
    """Vue principale pour afficher la page de connexion/inscription"""
    return render(request, 'login.html')

@csrf_exempt
@require_http_methods(["POST"])
def register_user(request):
    """Vue pour enregistrer un nouvel utilisateur dans la base de données"""
    try:
        logger.info(f"Requête d'inscription reçue: {request.method}")
        print(f"🔍 Requête d'inscription: {request.method}")
        
        data = json.loads(request.body)
        print(f"📝 Données reçues: {data}")
        
        first_name = data.get('first_name', '').strip()
        last_name = data.get('last_name', '').strip()
        email = data.get('email', '').strip().lower()
        password = data.get('password', '')
        confirm_password = data.get('confirm_password', '')
        
        # Validation des données
        if not all([first_name, last_name, email, password, confirm_password]):
            missing_fields = []
            if not first_name: missing_fields.append('prénom')
            if not last_name: missing_fields.append('nom')
            if not email: missing_fields.append('email')
            if not password: missing_fields.append('mot de passe')
            if not confirm_password: missing_fields.append('confirmation mot de passe')
            
            error_msg = f"Champs manquants: {', '.join(missing_fields)}"
            print(f"❌ {error_msg}")
            return JsonResponse({
                'success': False,
                'message': error_msg
            })
        
        if password != confirm_password:
            print("❌ Les mots de passe ne correspondent pas")
            return JsonResponse({
                'success': False,
                'message': 'Les mots de passe ne correspondent pas'
            })
        
        if len(password) < 6:
            print("❌ Mot de passe trop court")
            return JsonResponse({
                'success': False,
                'message': 'Le mot de passe doit contenir au moins 6 caractères'
            })
        
        # Vérifier si l'email existe déjà
        if CustomUser.objects.filter(email=email).exists():
            print(f"❌ Email déjà existant: {email}")
            return JsonResponse({
                'success': False,
                'message': 'Un compte avec cet email existe déjà'
            })
        
        # Créer le nouvel utilisateur
        print("🔄 Création de l'utilisateur...")
        try:
            user = CustomUser.objects.create_user(
                username=email,
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name
            )
            
            print(f"✅ Utilisateur créé avec succès:")
            print(f"   - ID: {user.id}")
            print(f"   - Email: {user.email}")
            print(f"   - Nom complet: {user.first_name} {user.last_name}")
            
            return JsonResponse({
                'success': True,
                'message': f'Compte créé avec succès pour {first_name} {last_name}!',
                'user_id': user.id,
                'debug_info': {
                    'user_count': CustomUser.objects.count(),
                    'created_user': {
                        'id': user.id,
                        'email': user.email,
                        'name': f"{user.first_name} {user.last_name}"
                    }
                }
            })
            
        except Exception as create_error:
            print(f"❌ Erreur lors de la création: {create_error}")
            logger.error(f"Erreur création utilisateur: {create_error}")
            return JsonResponse({
                'success': False,
                'message': f'Erreur lors de la création du compte: {str(create_error)}'
            })
        
    except json.JSONDecodeError as json_error:
        print(f"❌ Erreur JSON: {json_error}")
        return JsonResponse({
            'success': False,
            'message': 'Données JSON invalides'
        })
    except Exception as e:
        print(f"❌ Erreur générale: {e}")
        logger.error(f"Erreur générale inscription: {e}")
        return JsonResponse({
            'success': False,
            'message': f'Erreur serveur: {str(e)}'
        })

@csrf_exempt
@require_http_methods(["POST"])
def login_user(request):
    """Vue pour connecter un utilisateur"""
    try:
        print(f"🔍 Tentative de connexion")
        
        data = json.loads(request.body)
        
        email = data.get('email', '').strip().lower()
        password = data.get('password', '')
        remember_me = data.get('remember_me', False)
        
        print(f"📝 Données de connexion: {email}, remember_me: {remember_me}")
        
        if not email or not password:
            return JsonResponse({
                'success': False,
                'message': 'Email et mot de passe requis'
            })
        
        user = authenticate(request, username=email, password=password)
        
        if user is not None:
            login(request, user)
            
            if not remember_me:
                request.session.set_expiry(0)
            else:
                request.session.set_expiry(1209600)
            
            print(f"✅ Connexion réussie pour: {user.email}")
            
            return JsonResponse({
                'success': True,
                'message': f'Bienvenue {user.first_name}!',
                'redirect_url': '/dashboard/'
            })
        else:
            print(f"❌ Échec de l'authentification pour: {email}")
            return JsonResponse({
                'success': False,
                'message': 'Email ou mot de passe incorrect'
            })
            
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'message': 'Données JSON invalides'
        })
    except Exception as e:
        print(f"❌ Erreur de connexion: {e}")
        return JsonResponse({
            'success': False,
            'message': f'Erreur: {str(e)}'
        })

@login_required
def dashboard(request):
    """Page dashboard après connexion"""
    return render(request, 'dashboard.html', {
        'user': request.user
    })

def logout_user(request):
    """Déconnexion"""
    logout(request)
    return redirect('login')

def test_db_connection(request):
    """Vue pour tester la connexion à la base de données"""
    try:
        from django.db import connection
        cursor = connection.cursor()
        cursor.execute("SELECT 1")
        
        user_count = CustomUser.objects.count()
        users = CustomUser.objects.all().order_by('-date_joined')[:10]
        
        return JsonResponse({
            'success': True,
            'message': 'Connexion à la base de données OK',
            'user_count': user_count,
            'database_name': connection.settings_dict['NAME'],
            'users': [
                {
                    'id': user.id,
                    'email': user.email,
                    'first_name': user.first_name,
                    'last_name': user.last_name,
                    'created_at': user.date_joined.strftime('%Y-%m-%d %H:%M:%S')
                } for user in users
            ]
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': f'Erreur de base de données: {str(e)}'
        })

# ==================== GESTION DES UTILISATEURS ====================

@login_required
def gestion_utilisateurs_view(request):
    users = User.objects.all()
    total_users = users.count()
    active_users = users.filter(is_active=True).count()
    inactive_users = total_users - active_users

    week_ago = timezone.now() - timedelta(days=7)
    if hasattr(User, 'created_at'):
        new_users = users.filter(created_at__gte=week_ago).count()
    else:
        new_users = users.filter(date_joined__gte=week_ago).count()

    stats_by_role = {
        'caissier': users.filter(role='caissier').count(),
        'agent': users.filter(role='agent').count(),
        'admin': users.filter(role='admin').count(),
    }

    context = {
        'users': users,
        'total_users': total_users,
        'active_users': active_users,
        'inactive_users': inactive_users,
        'new_users': new_users,
        'stats_by_role': stats_by_role,
    }
    return render(request, 'gestion_utilisateurs.html', context)

@csrf_exempt
@login_required
@require_http_methods(["DELETE"])
def supprimer_utilisateur(request, user_id):
    """API pour supprimer un utilisateur"""
    try:
        user = get_object_or_404(User, id=user_id)
        
        if user.id == request.user.id:
            return JsonResponse({
                'success': False,
                'message': 'Vous ne pouvez pas supprimer votre propre compte'
            }, status=400)
        
        if user.is_superuser and not request.user.is_superuser:
            return JsonResponse({
                'success': False,
                'message': 'Vous n\'avez pas les permissions pour supprimer cet utilisateur'
            }, status=403)
        
        user_name = f"{user.first_name} {user.last_name}"
        user_email = user.email
        user.delete()
        
        logger.info(f"Utilisateur supprimé par {request.user.email}: {user_email}")
        
        return JsonResponse({
            'success': True,
            'message': f'Utilisateur "{user_name}" supprimé avec succès'
        })
        
    except Exception as e:
        logger.error(f"Erreur lors de la suppression: {e}")
        return JsonResponse({
            'success': False,
            'message': f'Erreur serveur: {str(e)}'
        }, status=500)

@csrf_exempt
@require_http_methods(["POST"])
def toggle_utilisateur(request, user_id):
    """API pour activer/désactiver un utilisateur"""
    try:
        user = get_object_or_404(User, id=user_id)
        
        if user.id == request.user.id:
            return JsonResponse({
                'success': False,
                'message': 'Vous ne pouvez pas désactiver votre propre compte'
            }, status=400)
        
        user.is_active = not user.is_active
        user.save()
        
        status_text = "activé" if user.is_active else "désactivé"
        logger.info(f"Utilisateur {status_text} par {request.user.email}: {user.email}")
        
        return JsonResponse({
            'success': True,
            'message': f'Utilisateur "{user.first_name} {user.last_name}" {status_text} avec succès',
            'new_status': user.is_active
        })
        
    except Exception as e:
        logger.error(f"Erreur lors du changement de statut: {e}")
        return JsonResponse({
            'success': False,
            'message': f'Erreur serveur: {str(e)}'
        }, status=500)

@csrf_exempt
@require_http_methods(["POST"])
def ajouter_utilisateur(request):
    """API pour ajouter un nouvel utilisateur"""
    try:
        data = json.loads(request.body)
        
        first_name = data.get('first_name', '').strip()
        last_name = data.get('last_name', '').strip()
        email = data.get('email', '').strip().lower()
        password = data.get('password', '')
        role = data.get('role', '')
        is_active = data.get('is_active', True)
        
        if not all([first_name, last_name, email, password, role]):
            return JsonResponse({
                'success': False,
                'message': 'Tous les champs sont requis'
            }, status=400)
        
        if len(password) < 6:
            return JsonResponse({
                'success': False,
                'message': 'Le mot de passe doit contenir au moins 6 caractères'
            }, status=400)
        
        if User.objects.filter(email=email).exists():
            return JsonResponse({
                'success': False,
                'message': 'Un utilisateur avec cet email existe déjà'
            }, status=400)
        
        user = User.objects.create_user(
            username=email,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name,
            is_active=is_active,
            role=role
        )
        
        logger.info(f"Nouvel utilisateur créé par {request.user.email}: {user.email} (rôle: {role})")
        
        return JsonResponse({
            'success': True,
            'message': f'Utilisateur "{first_name} {last_name}" créé avec succès',
            'user_id': user.id
        })
        
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'message': 'Données JSON invalides'
        }, status=400)
    except Exception as e:
        logger.error(f"Erreur lors de la création d'utilisateur: {e}")
        return JsonResponse({
            'success': False,
            'message': f'Erreur serveur: {str(e)}'
        }, status=500)

@csrf_exempt
@require_http_methods(["PUT"])
@csrf_exempt
@require_http_methods(["PUT"])
def modifier_utilisateur(request, user_id):
    """API pour modifier un utilisateur"""
    try:
        data = json.loads(request.body)
        user = get_object_or_404(User, id=user_id)
        
        first_name = data.get('first_name', '').strip()
        last_name = data.get('last_name', '').strip()
        email = data.get('email', '').strip().lower()
        password = data.get('password', '').strip()  # IMPORTANT: Récupérer le mot de passe
        role = data.get('role', '')
        is_active = data.get('is_active', True)
        
        # Validation des champs requis
        if not all([first_name, last_name, email, role]):
            return JsonResponse({
                'success': False,
                'message': 'Tous les champs sont requis'
            }, status=400)
        
        # Validation du mot de passe s'il est fourni
        if password and len(password) < 6:
            return JsonResponse({
                'success': False,
                'message': 'Le mot de passe doit contenir au moins 6 caractères'
            }, status=400)
        
        # Vérifier si l'email existe déjà pour un autre utilisateur
        if User.objects.filter(email=email).exclude(id=user_id).exists():
            return JsonResponse({
                'success': False,
                'message': 'Un utilisateur avec cet email existe déjà'
            }, status=400)
        
        # Mettre à jour les champs de base
        user.first_name = first_name
        user.last_name = last_name
        user.email = email
        user.username = email  # Important si vous utilisez email comme username
        user.role = role
        user.is_active = is_active
        
        # MODIFICATION DU MOT DE PASSE - PARTIE CRITIQUE
        if password:  # Si un mot de passe est fourni
            user.set_password(password)  # Utiliser set_password pour hasher
            print(f"Mot de passe modifié pour l'utilisateur: {user.email}")  # Debug
            logger.info(f"Mot de passe modifié pour l'utilisateur: {user.email}")
        
        # Sauvegarder les modifications
        user.save()
        
        logger.info(f"Utilisateur modifié par {request.user.email}: {user.email}")
        
        return JsonResponse({
            'success': True,
            'message': f'Utilisateur "{first_name} {last_name}" modifié avec succès'
        })
        
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'message': 'Données JSON invalides'
        }, status=400)
    except Exception as e:
        logger.error(f"Erreur lors de la modification: {e}")
        print(f"Erreur lors de la modification: {e}")  # Debug
        return JsonResponse({
            'success': False,
            'message': f'Erreur serveur: {str(e)}'
        }, status=500)

# ==================== GESTION DES ENTITÉS ====================

@login_required
def parametrage_view(request):
    """Vue pour afficher la page de paramétrage"""
    entites = Entite.objects.filter(active=True, created_by=request.user).order_by('-date_creation')
    
    total_entites = entites.count()
    total_valeur = entites.aggregate(Sum('prix_unitaire'))['prix_unitaire__sum'] or 0
    
    context = {
        'entites': entites,
        'total_entites': total_entites,
        'total_valeur': total_valeur,
    }
    return render(request, 'parametrage.html', context)

@login_required
def ajouter_entite(request):
    """API pour ajouter une nouvelle entité"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            
            code_entite = data.get('codeEntite', '').strip().upper()
            nom_entite = data.get('entite', '').strip()
            ville = data.get('ville', '').strip()
            prix_unitaire = data.get('prixUnitaire')
            
            if not all([code_entite, nom_entite, ville, prix_unitaire]):
                return JsonResponse({
                    'success': False,
                    'message': 'Tous les champs sont requis'
                }, status=400)
            
            if Entite.objects.filter(code_entite=code_entite, created_by=request.user).exists():
                return JsonResponse({
                    'success': False,
                    'message': f'Le code entité "{code_entite}" existe déjà'
                }, status=400)
            
            entite = Entite.objects.create(
                code_entite=code_entite,
                nom_entite=nom_entite,
                ville=ville,
                prix_unitaire=float(prix_unitaire),
                created_by=request.user
            )
            
            return JsonResponse({
                'success': True,
                'message': f'Entité "{nom_entite}" ajoutée avec succès',
                'entite': {
                    'id': entite.id,
                    'code_entite': entite.code_entite,
                    'nom_entite': entite.nom_entite,
                    'ville': entite.ville,
                    'prix_unitaire': float(entite.prix_unitaire),
                    'date_creation': entite.date_creation.strftime('%d/%m/%Y')
                }
            })
            
        except ValueError:
            return JsonResponse({
                'success': False,
                'message': 'Prix unitaire invalide'
            }, status=400)
        except Exception as e:
            return JsonResponse({
                'success': False,
                'message': f'Erreur serveur: {str(e)}'
            }, status=500)
    
    return JsonResponse({'success': False, 'message': 'Méthode non autorisée'}, status=405)

@login_required
def supprimer_entite(request, entite_id):
    """API pour supprimer une entité"""
    if request.method == 'DELETE':
        try:
            entite = Entite.objects.get(id=entite_id, created_by=request.user)
            nom_entite = entite.nom_entite
            entite.delete()
            
            return JsonResponse({
                'success': True,
                'message': f'Entité "{nom_entite}" supprimée avec succès'
            })
        except Entite.DoesNotExist:
            return JsonResponse({
                'success': False,
                'message': 'Entité non trouvée'
            }, status=404)
        except Exception as e:
            return JsonResponse({
                'success': False,
                'message': f'Erreur serveur: {str(e)}'
            }, status=500)
    
    return JsonResponse({'success': False, 'message': 'Méthode non autorisée'}, status=405)

@csrf_exempt
def modifier_entite(request, entite_id):
    if request.method == 'PUT':
        try:
            data = json.loads(request.body)
            
            entite = get_object_or_404(Entite, id=entite_id)
            entite.code_entite = data.get('codeEntite')
            entite.nom_entite = data.get('entite')
            entite.ville = data.get('ville')
            entite.prix_unitaire = float(data.get('prixUnitaire'))
            
            entite.save()
            
            return JsonResponse({
                'success': True,
                'message': 'Entité modifiée avec succès!'
            })
            
        except Exception as e:
            return JsonResponse({
                'success': False,
                'message': f'Erreur lors de la modification: {str(e)}'
            })
    
    return JsonResponse({'success': False, 'message': 'Méthode non autorisée'})

@login_required
def rechercher_entites(request):
    """API pour rechercher des entités"""
    search_term = request.GET.get('q', '').strip()
    
    if search_term:
        entites = Entite.objects.filter(
            Q(code_entite__icontains=search_term) |
            Q(nom_entite__icontains=search_term) |
            Q(ville__icontains=search_term),
            active=True,
            created_by=request.user
        ).order_by('-date_creation')
    else:
        entites = Entite.objects.filter(
            active=True,
            created_by=request.user
        ).order_by('-date_creation')
    
    entites_data = [{
        'id': entite.id,
        'code_entite': entite.code_entite,
        'nom_entite': entite.nom_entite,
        'ville': entite.ville,
        'prix_unitaire': float(entite.prix_unitaire),
        'date_creation': entite.date_creation.strftime('%d/%m/%Y')
    } for entite in entites]
    
    return JsonResponse({
        'success': True,
        'entites': entites_data
    })

@login_required
def exporter_entites(request):
    """Exporter les entités en CSV"""
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="entites.csv"'
    
    writer = csv.writer(response)
    writer.writerow(['Code Entité', 'Nom Entité', 'Ville', 'Prix Unitaire', 'Date Création'])
    
    entites = Entite.objects.filter(active=True, created_by=request.user)
    for entite in entites:
        writer.writerow([
            entite.code_entite,
            entite.nom_entite,
            entite.ville,
            entite.prix_unitaire,
            entite.date_creation.strftime('%d/%m/%Y')
        ])
    
    return response



from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.contrib import messages
from django.views.decorators.csrf import csrf_exempt
import json
from .models import Demandeur


def gestion_demandeurs(request):
    if request.method == 'POST':
        # Ajouter un demandeur
        code = request.POST.get('code')
        nom = request.POST.get('nom')
        prenom = request.POST.get('prenom')
        telephone = request.POST.get('telephone')
        cin = request.POST.get('cin')
        type_demandeur = request.POST.get('type_demandeur')
        is_active = request.POST.get('is_active') == 'on'
        
        try:
            demandeur = Demandeur.objects.create(
                code=code,
                nom=nom,
                prenom=prenom,
                telephone=telephone,
                cin=cin,
                type_demandeur=type_demandeur,
                is_active=is_active
            )
            messages.success(request, f'Demandeur {demandeur.nom_complet} ajouté avec succès!')
        except Exception as e:
            messages.error(request, f'Erreur: {str(e)}')
        
        return redirect('gestion_demandeurs')
    
    # GET request
    demandeurs = Demandeur.objects.all().order_by('-created_at')
    total_demandeurs = demandeurs.count()
    active_demandeurs = demandeurs.filter(is_active=True).count()
    
    context = {
        'demandeurs': demandeurs,
        'total_demandeurs': total_demandeurs,
        'active_demandeurs': active_demandeurs,
    }
    
    return render(request, 'gestion_demandeurs.html', context)

def modifier_demandeur(request, demandeur_id):
    demandeur = get_object_or_404(Demandeur, id=demandeur_id)
    
    if request.method == 'POST':
        demandeur.code = request.POST.get('code')
        demandeur.nom = request.POST.get('nom')
        demandeur.prenom = request.POST.get('prenom')
        demandeur.telephone = request.POST.get('telephone')
        demandeur.cin = request.POST.get('cin')
        demandeur.type_demandeur = request.POST.get('type_demandeur')
        demandeur.is_active = request.POST.get('is_active') == 'on'
        
        try:
            demandeur.save()
            messages.success(request, f'Demandeur {demandeur.nom_complet} modifié avec succès!')
        except Exception as e:
            messages.error(request, f'Erreur: {str(e)}')
    
    return redirect('gestion_demandeurs')

def supprimer_demandeur(request, demandeur_id):
    demandeur = get_object_or_404(Demandeur, id=demandeur_id)
    nom_complet = demandeur.nom_complet
    
    try:
        demandeur.delete()
        messages.success(request, f'Demandeur {nom_complet} supprimé avec succès!')
    except Exception as e:
        messages.error(request, f'Erreur: {str(e)}')
    
    return redirect('gestion_demandeurs')

def toggle_demandeur(request, demandeur_id):
    demandeur = get_object_or_404(Demandeur, id=demandeur_id)
    demandeur.is_active = not demandeur.is_active
    demandeur.save()
    
    status = "activé" if demandeur.is_active else "désactivé"
    messages.success(request, f'Demandeur {demandeur.nom_complet} {status} avec succès!')
    
    return redirect('gestion_demandeurs')




from django.shortcuts import render, get_object_or_404
from django.views.generic.edit import CreateView
from django.urls import reverse_lazy
from django.http import JsonResponse
from decimal import Decimal, InvalidOperation
from django.contrib.auth.mixins import LoginRequiredMixin

from .forms import VenteForm
from .models import Vente, Demandeur, Entite

class VenteCreateView(LoginRequiredMixin, CreateView):
    model = Vente
    form_class = VenteForm
    template_name = 'creer_vente.html'
    success_url = reverse_lazy('vente_succes')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        current_entity = Entite.objects.filter(active=True).first()
        context['prix_actuel_par_gramme'] = current_entity.prix_unitaire if current_entity else Decimal('0.00')
        context['code_entite_actuel'] = current_entity.code_entite if current_entity else 'N/A'
        return context

    def form_valid(self, form):
        if not self.request.user.is_authenticated:
            form.add_error(None, "Vous devez être connecté pour enregistrer une vente.")
            return self.form_invalid(form)

        selected_demandeur_id = self.request.POST.get('demandeur_recherche')
        if not selected_demandeur_id:
            form.add_error(None, "Veuillez sélectionner un demandeur.")
            return self.form_invalid(form)

        demandeur = get_object_or_404(Demandeur, id=selected_demandeur_id)
        form.instance.demandeur = demandeur

        current_entity = Entite.objects.filter(active=True).first()
        if not current_entity:
            form.add_error(None, "Prix par gramme non défini. Veuillez contacter l'administrateur.")
            return self.form_invalid(form)

        prix_par_gramme = current_entity.prix_unitaire
        form.instance.prix_par_gramme = prix_par_gramme
        form.instance.prix_total_paye = form.cleaned_data['prix_total_paye']

        try:
            if prix_par_gramme == Decimal('0.00'):
                form.add_error('prix_total_paye', "Le prix par gramme ne peut pas être zéro.")
                return self.form_invalid(form)

            quantite = form.instance.prix_total_paye / prix_par_gramme
            form.instance.quantite_grammes = quantite.quantize(Decimal('0.01'))
        except InvalidOperation:
            form.add_error('prix_total_paye', "Prix invalide.")
            return self.form_invalid(form)

        form.instance.enregistre_par = self.request.user

        # Stocker les infos dans la session pour la page succès
        self.request.session['dernier_demandeur_nom'] = f"{demandeur.nom} {demandeur.prenom}"
        self.request.session['dernier_telephone'] = demandeur.telephone
        self.request.session['dernier_cin'] = demandeur.cin
        self.request.session['dernier_quantite'] = str(form.instance.quantite_grammes)
        self.request.session['dernier_prix'] = str(form.instance.prix_total_paye)

        return super().form_valid(form)

def vente_succes_view(request):
    context = {
        'nom_complet': request.session.pop('dernier_demandeur_nom', 'N/A'),
        'telephone': request.session.pop('dernier_telephone', 'N/A'),
        'cin': request.session.pop('dernier_cin', 'N/A'),
        'quantite': request.session.pop('dernier_quantite', '0.00'),
        'prix_total': request.session.pop('dernier_prix', '0.00'),
    }
    return render(request, 'vente_succes.html', context)

def obtenir_details_demandeur(request):
    demandeur_id = request.GET.get('demandeur_id')
    if not demandeur_id:
        return JsonResponse({'error': 'ID de demandeur manquant'}, status=400)
    try:
        demandeur = Demandeur.objects.get(id=demandeur_id)
        return JsonResponse({
            'nom': demandeur.nom,
            'prenom': demandeur.prenom,
            'telephone': demandeur.telephone,
            'cin': demandeur.cin,
            'nom_complet': f"{demandeur.nom} {demandeur.prenom}",
        })
    except Demandeur.DoesNotExist:
        return JsonResponse({'error': 'Demandeur non trouvé'}, status=404)


from django.shortcuts import get_object_or_404, render
from django.views.generic.edit import CreateView
from django.urls import reverse_lazy
from django.http import JsonResponse
from decimal import Decimal, InvalidOperation
from django.contrib.auth.mixins import LoginRequiredMixin
from .forms import VenteForm
from .models import Vente, Demandeur, Entite

class VenteCreateView(LoginRequiredMixin, CreateView):
    model = Vente
    form_class = VenteForm
    template_name = 'creer_vente.html'
    success_url = reverse_lazy('vente_succes')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        current_entity = Entite.objects.filter(active=True).first()
        context['prix_actuel_par_gramme'] = current_entity.prix_unitaire if current_entity else Decimal('0.00')
        
        # Générer le prochain numéro de bon
        if current_entity:
            # Compter les ventes existantes pour cette entité + 1
            derniere_vente = Vente.objects.filter(demandeur__isnull=False).count()
            prochain_numero = 250001 + derniere_vente
            numero_bon = f"BG/{current_entity.code_entite}-{prochain_numero:06d}"
            context['code_entite_actuel'] = numero_bon
        else:
            context['code_entite_actuel'] = 'BG/N/A-250001'
            
        return context

    def form_valid(self, form):
        if not self.request.user.is_authenticated:
            form.add_error(None, "Vous devez être connecté pour enregistrer une vente.")
            return self.form_invalid(form)

        selected_demandeur_id = self.request.POST.get('demandeur_recherche')
        if not selected_demandeur_id:
            form.add_error(None, "Veuillez sélectionner un demandeur.")
            return self.form_invalid(form)

        demandeur = get_object_or_404(Demandeur, id=selected_demandeur_id)
        form.instance.demandeur = demandeur

        current_entity = Entite.objects.filter(active=True).first()
        if not current_entity:
            form.add_error(None, "Prix par gramme non défini. Veuillez contacter l'administrateur.")
            return self.form_invalid(form)

        prix_par_gramme = current_entity.prix_unitaire
        form.instance.prix_par_gramme = prix_par_gramme
        form.instance.prix_total_paye = form.cleaned_data['prix_total_paye']

        try:
            if prix_par_gramme == Decimal('0.00'):
                form.add_error('prix_total_paye', "Le prix par gramme ne peut pas être zéro.")
                return self.form_invalid(form)
            quantite = form.instance.prix_total_paye / prix_par_gramme
            form.instance.quantite_grammes = quantite.quantize(Decimal('0.01'))
        except InvalidOperation:
            form.add_error('prix_total_paye', "Prix invalide.")
            return self.form_invalid(form)

        form.instance.enregistre_par = self.request.user
        
        # Générer le numéro de bon final
        derniere_vente = Vente.objects.count()
        prochain_numero = 250001 + derniere_vente
        numero_bon_final = f"BG/{current_entity.code_entite}-{prochain_numero:06d}"
        
        # Stocker les infos dans la session pour la page succès
        self.request.session['dernier_demandeur_nom'] = f"{demandeur.nom} {demandeur.prenom}"
        self.request.session['dernier_telephone'] = demandeur.telephone
        self.request.session['dernier_cin'] = demandeur.cin
        self.request.session['dernier_quantite'] = str(form.instance.quantite_grammes)
        self.request.session['dernier_prix'] = str(form.instance.prix_total_paye)
        self.request.session['dernier_code_bon'] = numero_bon_final
        
        return super().form_valid(form)
from django.shortcuts import render
from django.utils import timezone
from datetime import datetime

def vente_succes_view(request):
    # Récupérer la date depuis la session ou utiliser la date actuelle
    date_vente_str = request.session.pop('dernier_date_vente', None)
    
    if date_vente_str:
        # Si la date est stockée dans la session, la parser
        try:
            date_vente = datetime.fromisoformat(date_vente_str.replace('Z', '+00:00'))
        except:
            date_vente = timezone.now()
    else:
        # Sinon utiliser la date actuelle
        date_vente = timezone.now()
    
    context = {
        'code_bon': request.session.pop('dernier_code_bon', 'N/A'),
        'nom_complet': request.session.pop('dernier_demandeur_nom', 'N/A'),
        'telephone': request.session.pop('dernier_telephone', 'N/A'),
        'cin': request.session.pop('dernier_cin', 'N/A'),
        'quantite': request.session.pop('dernier_quantite', '0.00'),
        'prix_total': request.session.pop('dernier_prix', '0.00'),
        'date_vente': date_vente,  # Ajouter la date ici
    }
    return render(request, 'vente_succes.html', context)


def obtenir_details_demandeur(request):
    demandeur_id = request.GET.get('demandeur_id')
    if not demandeur_id:
        return JsonResponse({'error': 'ID de demandeur manquant'}, status=400)
    try:
        demandeur = Demandeur.objects.get(id=demandeur_id)
        return JsonResponse({
            'nom': demandeur.nom,
            'prenom': demandeur.prenom,
            'telephone': demandeur.telephone,
            'cin': demandeur.cin,
            'nom_complet': f"{demandeur.nom} {demandeur.prenom}",
        })
    except Demandeur.DoesNotExist:
        return JsonResponse({'error': 'Demandeur non trouvé'}, status=404)
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Sum, Count
from django.utils import timezone
from datetime import datetime, timedelta, time
from .models import Vente

def dashboard_ventes(request):
    # Votre code existant reste identique
    print("=== DÉBOGAGE FILTRAGE COMPLET ===")
    print(f"Méthode: {request.method}")
    print(f"Paramètres GET: {dict(request.GET)}")
    
    # Récupérer les paramètres de filtrage
    filtre_type = request.GET.get('filtre', 'tous')
    date_debut = request.GET.get('date_debut')
    date_fin = request.GET.get('date_fin')
    
    print(f"Filtre type: {filtre_type}")
    print(f"Date début: {date_debut}")
    print(f"Date fin: {date_fin}")
    
    # Base queryset
    ventes = Vente.objects.select_related('demandeur').all()
    print(f"Total ventes avant filtre: {ventes.count()}")
    
    # 🔧 AFFICHER QUELQUES DATES POUR DEBUG
    if ventes.exists():
        print("=== DATES DES VENTES EXISTANTES ===")
        for vente in ventes[:5]:  # Afficher les 5 premières
            print(f"Vente #{vente.id}: {vente.date_vente} (type: {type(vente.date_vente)})")
    
    # 🔧 TIMEZONE ACTUEL
    maintenant = timezone.now()
    print(f"Timezone actuel: {maintenant} (timezone: {maintenant.tzinfo})")
    
    # Appliquer les filtres avec corrections
    if filtre_type == 'aujourd_hui':
        # 🔧 CORRECTION: Utiliser le début et la fin de la journée
        aujourd_hui = timezone.now().date()
        debut_jour = timezone.make_aware(datetime.combine(aujourd_hui, time.min))
        fin_jour = timezone.make_aware(datetime.combine(aujourd_hui, time.max))
        
        print(f"Filtrage aujourd'hui:")
        print(f"  - Date: {aujourd_hui}")
        print(f"  - Début: {debut_jour}")
        print(f"  - Fin: {fin_jour}")
        
        ventes = ventes.filter(date_vente__range=[debut_jour, fin_jour])
        print(f"Ventes aujourd'hui: {ventes.count()}")
        
    elif filtre_type == 'semaine':
        # 🔧 CORRECTION: Utiliser une plage de 7 jours complète
        maintenant = timezone.now()
        il_y_a_7_jours = maintenant - timedelta(days=7)
        
        print(f"Filtrage semaine:")
        print(f"  - Maintenant: {maintenant}")
        print(f"  - Il y a 7 jours: {il_y_a_7_jours}")
        
        ventes = ventes.filter(date_vente__gte=il_y_a_7_jours)
        print(f"Ventes cette semaine: {ventes.count()}")
        
    elif filtre_type == 'mois':
        # 🔧 CORRECTION: Utiliser une plage de 30 jours complète
        maintenant = timezone.now()
        il_y_a_30_jours = maintenant - timedelta(days=30)
        
        print(f"Filtrage mois:")
        print(f"  - Maintenant: {maintenant}")
        print(f"  - Il y a 30 jours: {il_y_a_30_jours}")
        
        ventes = ventes.filter(date_vente__gte=il_y_a_30_jours)
        print(f"Ventes ce mois: {ventes.count()}")
        
    elif filtre_type == 'personnalise' and date_debut and date_fin:
        try:
            # 🔧 CORRECTION: Utiliser des plages complètes pour les dates personnalisées
            debut = datetime.strptime(date_debut, '%Y-%m-%d').date()
            fin = datetime.strptime(date_fin, '%Y-%m-%d').date()
            
            debut_datetime = timezone.make_aware(datetime.combine(debut, time.min))
            fin_datetime = timezone.make_aware(datetime.combine(fin, time.max))
            
            print(f"Filtrage personnalisé:")
            print(f"  - Début: {debut} -> {debut_datetime}")
            print(f"  - Fin: {fin} -> {fin_datetime}")
            
            ventes = ventes.filter(date_vente__range=[debut_datetime, fin_datetime])
            print(f"Ventes période personnalisée: {ventes.count()}")
        except ValueError as e:
            print(f"Erreur de date: {e}")
    
    # Ordonner par date décroissante
    ventes = ventes.order_by('-date_vente')
    
    # 🔧 AFFICHER LES VENTES FILTRÉES
    print("=== VENTES APRÈS FILTRAGE ===")
    for vente in ventes[:3]:  # Afficher les 3 premières
        print(f"Vente #{vente.id}: {vente.date_vente}")
    
    # Calculer les statistiques
    sales_summary = ventes.aggregate(
        total_quantite=Sum('quantite_grammes'),
        total_ventes=Count('pk'),
        total_revenu=Sum('prix_total_paye')
    )
    
    total_quantite = sales_summary['total_quantite'] or 0.0
    total_ventes = sales_summary['total_ventes'] or 0
    total_revenu = sales_summary['total_revenu'] or 0.0
    
    print(f"Statistiques finales:")
    print(f"- Total ventes: {total_ventes}")
    print(f"- Total quantité: {total_quantite}")
    print(f"- Total revenu: {total_revenu}")
    
    context = {
        'ventes': ventes,
        'total_quantite': total_quantite,
        'total_ventes': total_ventes,
        'total_revenu': total_revenu,
        'filtre_actuel': filtre_type,
        'date_debut': date_debut,
        'date_fin': date_fin,
    }
    
    print("=== FIN DÉBOGAGE ===")
    return render(request, 'dashboard_vente.html', context)

# NOUVELLE VUE pour annuler une vente
def annuler_vente(request, vente_id):
    """
    Vue pour annuler une vente (remplace supprimer_vente)
    """
    vente = get_object_or_404(Vente, pk=vente_id)
    
    # Sauvegarder les informations pour le message
    client_nom = f"{vente.demandeur.nom} {vente.demandeur.prenom}"
    quantite = vente.quantite_grammes
    montant = vente.prix_total_paye
    
    # Supprimer la vente
    vente.delete()
    
    # Message de confirmation avec HTML
    messages.success(
        request, 
        f"✅ <strong>Vente annulée avec succès !</strong><br>"
        f"<strong>Client :</strong> {client_nom}<br>"
        f"<strong>Quantité :</strong> {quantite}g<br>"
        f"<strong>Montant :</strong> {montant} DHS",
        extra_tags='safe'
    )
    
    return redirect('dashboard_ventes')



from django.shortcuts import get_object_or_404, render
from django.http import JsonResponse
from django.contrib import messages
from django.shortcuts import redirect
from django.db.models import Sum
from .models import Vente, Demandeur
from decimal import Decimal

def ticket_vente(request, vente_id):
    vente = get_object_or_404(Vente.objects.select_related('demandeur'), id=vente_id)
    context = {
        'code_bon': f'BON-{vente.id:04d}',
        'nom_complet': f'{vente.demandeur.nom} {vente.demandeur.prenom}',
        'telephone': vente.demandeur.telephone,
        'cin': vente.demandeur.cin,
        'quantite': vente.quantite_grammes,  # Garde en grammes pour JavaScript
        'prix_total': vente.prix_total_paye,
        'date_vente': vente.date_vente.strftime('%d/%m/%Y %H:%M'),
    }
    return render(request, 'pdf/ticket.html', context)
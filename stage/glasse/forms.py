from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.core.exceptions import ValidationError
from django.contrib.auth.password_validation import validate_password
from .models import CustomUser

class CustomUserCreationForm(UserCreationForm):
    """Formulaire d'inscription personnalisé"""
    
    first_name = forms.CharField(
        max_length=50,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'w-full p-3 mb-4 border border-blue-300 rounded focus:outline-none focus:ring-2 focus:ring-blue-500',
            'placeholder': 'Prénom',
            'id': 'first-name'
        }),
        label='Prénom'
    )
    
    last_name = forms.CharField(
        max_length=50,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'w-full p-3 mb-4 border border-blue-300 rounded focus:outline-none focus:ring-2 focus:ring-blue-500',
            'placeholder': 'Nom',
            'id': 'last-name'
        }),
        label='Nom'
    )
    
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'w-full p-3 mb-4 border border-blue-300 rounded focus:outline-none focus:ring-2 focus:ring-blue-500',
            'placeholder': 'Email',
            'id': 'register-email'
        }),
        label='Email'
    )
    
    password1 = forms.CharField(
        label='Mot de passe',
        widget=forms.PasswordInput(attrs={
            'class': 'w-full p-3 mb-4 border border-blue-300 rounded focus:outline-none focus:ring-2 focus:ring-blue-500',
            'placeholder': 'Mot de passe',
            'id': 'password'
        }),
        help_text='Votre mot de passe doit contenir au moins 8 caractères.'
    )
    
    password2 = forms.CharField(
        label='Confirmation du mot de passe',
        widget=forms.PasswordInput(attrs={
            'class': 'w-full p-3 mb-6 border border-blue-300 rounded focus:outline-none focus:ring-2 focus:ring-blue-500',
            'placeholder': 'Confirmer le mot de passe',
            'id': 'confirm-password'
        }),
        help_text='Entrez le même mot de passe que précédemment, pour vérification.'
    )

    class Meta:
        model = CustomUser
        fields = ('first_name', 'last_name', 'email', 'password1', 'password2')

    def clean_first_name(self):
        """Validation du prénom"""
        first_name = self.cleaned_data.get('first_name')
        if not first_name:
            raise ValidationError("Le prénom est obligatoire.")
        if len(first_name) < 2:
            raise ValidationError("Le prénom doit contenir au moins 2 caractères.")
        if not first_name.replace(' ', '').replace('-', '').isalpha():
            raise ValidationError("Le prénom ne peut contenir que des lettres, espaces et tirets.")
        return first_name.strip().title()

    def clean_last_name(self):
        """Validation du nom"""
        last_name = self.cleaned_data.get('last_name')
        if not last_name:
            raise ValidationError("Le nom est obligatoire.")
        if len(last_name) < 2:
            raise ValidationError("Le nom doit contenir au moins 2 caractères.")
        if not last_name.replace(' ', '').replace('-', '').isalpha():
            raise ValidationError("Le nom ne peut contenir que des lettres, espaces et tirets.")
        return last_name.strip().title()

    def clean_email(self):
        """Validation de l'email"""
        email = self.cleaned_data.get('email')
        if not email:
            raise ValidationError("L'email est obligatoire.")
        
        # Vérifier si l'email existe déjà
        if CustomUser.objects.filter(email=email).exists():
            raise ValidationError("Un compte avec cet email existe déjà.")
        
        # Validation du format email
        if '@' not in email or '.' not in email.split('@')[-1]:
            raise ValidationError("Veuillez entrer une adresse email valide.")
        
        return email.lower().strip()

    def clean_password1(self):
        """Validation du mot de passe"""
        password1 = self.cleaned_data.get('password1')
        if not password1:
            raise ValidationError("Le mot de passe est obligatoire.")
        
        # Validation de la longueur
        if len(password1) < 6:
            raise ValidationError("Le mot de passe doit contenir au moins 6 caractères.")
        
        # Validation de la complexité
        if password1.isdigit():
            raise ValidationError("Le mot de passe ne peut pas être entièrement numérique.")
        
        if password1.lower() in ['password', 'motdepasse', '123456', 'azerty']:
            raise ValidationError("Ce mot de passe est trop commun.")
        
        return password1

    def clean_password2(self):
        """Validation de la confirmation du mot de passe"""
        password1 = self.cleaned_data.get('password1')
        password2 = self.cleaned_data.get('password2')
        
        if password1 and password2:
            if password1 != password2:
                raise ValidationError("Les deux mots de passe ne correspondent pas.")
        
        return password2

    def clean(self):
        """Validation globale du formulaire"""
        cleaned_data = super().clean()
        first_name = cleaned_data.get('first_name')
        last_name = cleaned_data.get('last_name')
        email = cleaned_data.get('email')
        password1 = cleaned_data.get('password1')

        # Vérifier que le mot de passe ne contient pas le nom ou prénom
        if first_name and password1 and first_name.lower() in password1.lower():
            raise ValidationError("Le mot de passe ne doit pas contenir votre prénom.")
        
        if last_name and password1 and last_name.lower() in password1.lower():
            raise ValidationError("Le mot de passe ne doit pas contenir votre nom.")

        return cleaned_data

    def save(self, commit=True):
        """Sauvegarde de l'utilisateur"""
        user = super().save(commit=False)
        user.username = self.cleaned_data['email']  # Utiliser l'email comme username
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        
        if commit:
            user.save()
        return user


class CustomAuthenticationForm(AuthenticationForm):
    """Formulaire de connexion personnalisé"""
    
    username = forms.EmailField(
        label='Email',
        widget=forms.EmailInput(attrs={
            'class': 'w-full p-3 mb-6 border border-blue-300 rounded focus:outline-none focus:ring-2 focus:ring-blue-500',
            'placeholder': 'Adresse email',
            'id': 'login-email',
            'autofocus': True
        })
    )
    
    password = forms.CharField(
        label='Mot de passe',
        widget=forms.PasswordInput(attrs={
            'class': 'w-full p-3 mb-4 border border-blue-300 rounded focus:outline-none focus:ring-2 focus:ring-blue-500',
            'placeholder': 'Mot de passe',
            'id': 'login-password'
        })
    )
    
    remember_me = forms.BooleanField(
        required=False,
        label='Se souvenir de moi',
        widget=forms.CheckboxInput(attrs={
            'class': 'accent-blue-500',
            'id': 'remember-me'
        })
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].label = 'Email'
        
    def clean_username(self):
        """Validation de l'email de connexion"""
        username = self.cleaned_data.get('username')
        if username:
            return username.lower().strip()
        return username

    def clean(self):
        """Validation globale du formulaire de connexion"""
        cleaned_data = super().clean()
        username = cleaned_data.get('username')
        password = cleaned_data.get('password')

        if username and password:
            # Vérifier si l'utilisateur existe
            try:
                user = CustomUser.objects.get(email=username)
                if not user.is_active:
                    raise ValidationError("Ce compte a été désactivé.")
            except CustomUser.DoesNotExist:
                raise ValidationError("Aucun compte trouvé avec cet email.")

        return cleaned_data


class UserProfileForm(forms.ModelForm):
    """Formulaire pour modifier le profil utilisateur"""
    
    first_name = forms.CharField(
        max_length=50,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'w-full p-3 mb-4 border border-gray-300 rounded focus:outline-none focus:ring-2 focus:ring-blue-500',
            'placeholder': 'Prénom'
        }),
        label='Prénom'
    )
    
    last_name = forms.CharField(
        max_length=50,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'w-full p-3 mb-4 border border-gray-300 rounded focus:outline-none focus:ring-2 focus:ring-blue-500',
            'placeholder': 'Nom'
        }),
        label='Nom'
    )
    
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'w-full p-3 mb-4 border border-gray-300 rounded focus:outline-none focus:ring-2 focus:ring-blue-500',
            'placeholder': 'Email'
        }),
        label='Email'
    )

    class Meta:
        model = CustomUser
        fields = ('first_name', 'last_name', 'email')

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)

    def clean_email(self):
        """Validation de l'email pour la modification de profil"""
        email = self.cleaned_data.get('email')
        if email and self.user:
            # Vérifier si l'email existe déjà pour un autre utilisateur
            if CustomUser.objects.filter(email=email).exclude(id=self.user.id).exists():
                raise ValidationError("Un autre compte utilise déjà cet email.")
        return email.lower().strip() if email else email


class PasswordChangeForm(forms.Form):
    """Formulaire pour changer le mot de passe"""
    
    old_password = forms.CharField(
        label='Mot de passe actuel',
        widget=forms.PasswordInput(attrs={
            'class': 'w-full p-3 mb-4 border border-gray-300 rounded focus:outline-none focus:ring-2 focus:ring-blue-500',
            'placeholder': 'Mot de passe actuel'
        })
    )
    
    new_password1 = forms.CharField(
        label='Nouveau mot de passe',
        widget=forms.PasswordInput(attrs={
            'class': 'w-full p-3 mb-4 border border-gray-300 rounded focus:outline-none focus:ring-2 focus:ring-blue-500',
            'placeholder': 'Nouveau mot de passe'
        })
    )
    
    new_password2 = forms.CharField(
        label='Confirmation du nouveau mot de passe',
        widget=forms.PasswordInput(attrs={
            'class': 'w-full p-3 mb-4 border border-gray-300 rounded focus:outline-none focus:ring-2 focus:ring-blue-500',
            'placeholder': 'Confirmer le nouveau mot de passe'
        })
    )

    def __init__(self, user, *args, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)

    def clean_old_password(self):
        """Validation de l'ancien mot de passe"""
        old_password = self.cleaned_data.get('old_password')
        if not self.user.check_password(old_password):
            raise ValidationError("L'ancien mot de passe est incorrect.")
        return old_password

    def clean_new_password2(self):
        """Validation de la confirmation du nouveau mot de passe"""
        password1 = self.cleaned_data.get('new_password1')
        password2 = self.cleaned_data.get('new_password2')
        
        if password1 and password2:
            if password1 != password2:
                raise ValidationError("Les deux nouveaux mots de passe ne correspondent pas.")
        
        return password2

    def save(self):
        """Sauvegarde du nouveau mot de passe"""
        password = self.cleaned_data['new_password1']
        self.user.set_password(password)
        self.user.save()
        return self.user




from django import forms
from .models import Vente, Demandeur

class VenteForm(forms.ModelForm):
    demandeur_recherche = forms.ModelChoiceField(
        queryset=Demandeur.objects.all().order_by('nom', 'prenom'),
        label="Rechercher Demandeur",
        empty_label="Sélectionner un demandeur",
        required=True,
        widget=forms.Select(attrs={
            'class': 'form-control',
            'id': 'id_demandeur_recherche',
        })
    )
    prix_total_paye = forms.DecimalField(
        label="Prix total donné par le client (DHS)",
        max_digits=10,
        decimal_places=2,
        required=True,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'step': '0.01',
            'min': '0',
            'id': 'id_prix_total_paye',
        })
    )

    class Meta:
        model = Vente
        fields = ['demandeur', 'prix_total_paye']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['demandeur'].widget = forms.HiddenInput()
        self.fields['demandeur'].required = False

class VenteFormModification(forms.ModelForm):
    class Meta:
        model = Vente
        fields = ['quantite_grammes', 'prix_par_gramme', 'prix_total_paye']

        widgets = {
            'quantite_grammes': forms.NumberInput(attrs={
                'id': 'quantite',
                'class': 'form-control',
                'step': '0.01',
            }),
            'prix_par_gramme': forms.NumberInput(attrs={
                'id': 'prix_gramme',
                'class': 'form-control',
                'step': '0.01',
            }),
            'prix_total_paye': forms.NumberInput(attrs={
                'id': 'prix_total',
                'class': 'form-control',
                'step': '0.01',
            }),
            'date_vente': forms.DateInput(attrs={
                'type': 'date',
                'class': 'form-control',
            }),
        }

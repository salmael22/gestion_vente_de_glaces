from django.contrib import admin
from django.contrib.auth import get_user_model
from .models import Entite




User = get_user_model()

@admin.register(Entite)
class EntiteAdmin(admin.ModelAdmin):
    list_display = ['code_entite', 'nom_entite', 'ville', 'prix_unitaire', 'created_by', 'date_creation', 'active']
    list_filter = ['ville', 'active', 'date_creation', 'created_by']
    search_fields = ['code_entite', 'nom_entite', 'ville']
    readonly_fields = ['date_creation', 'date_modification']
    list_editable = ['active']
    
    fieldsets = (
        ('Informations principales', {
            'fields': ('code_entite', 'nom_entite', 'ville', 'prix_unitaire')
        }),
        ('Métadonnées', {
            'fields': ('created_by', 'active', 'date_creation', 'date_modification'),
            'classes': ('collapse',)
        }),
    )
    
    def save_model(self, request, obj, form, change):
        if not change:  # Si c'est une création
            obj.created_by = request.user
        super().save_model(request, obj, form, change)
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        return qs.filter(created_by=request.user)
    

    





    
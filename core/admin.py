from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from .models import UserProfile, Patient, CategorieExamen, Examen, Dossier, Resultat

class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'Profil'

class CustomUserAdmin(UserAdmin):
    inlines = (UserProfileInline,)

admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)

@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ['nom', 'prenom', 'sexe', 'telephone', 'age', 'date_creation']
    search_fields = ['nom', 'prenom', 'telephone']
    list_filter = ['sexe', 'date_creation']

@admin.register(CategorieExamen)
class CategorieExamenAdmin(admin.ModelAdmin):
    list_display = ['nom', 'description']
    search_fields = ['nom']

@admin.register(Examen)
class ExamenAdmin(admin.ModelAdmin):
    list_display = ['code', 'nom', 'categorie', 'prix', 'actif']
    search_fields = ['code', 'nom']
    list_filter = ['categorie', 'actif']
    list_editable = ['prix', 'actif']

@admin.register(Dossier)
class DossierAdmin(admin.ModelAdmin):
    list_display = ['numero', 'patient', 'statut', 'statut_paiement', 'montant_total', 'date_creation']
    search_fields = ['numero', 'patient__nom', 'patient__prenom']
    list_filter = ['statut', 'statut_paiement', 'date_creation']
    readonly_fields = ['numero', 'montant_total']

@admin.register(Resultat)
class ResultatAdmin(admin.ModelAdmin):
    list_display = ['dossier', 'examen', 'valide', 'date_saisie', 'saisi_par']
    search_fields = ['dossier__numero', 'examen__nom']
    list_filter = ['valide', 'date_saisie']


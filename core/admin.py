from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from .models import UserProfile, Patient, CategorieExamen, Examen, Dossier, Resultat, CabinetConfiguration

class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'Profil'

class CustomUserAdmin(UserAdmin):
    inlines = (UserProfileInline,)

admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)

from .models import SousElementExamen, ResultatSousElement

class SousElementExamenInline(admin.TabularInline):
    model = SousElementExamen
    extra = 1
    ordering = ['ordre']



@admin.register(ResultatSousElement)
class ResultatSousElementAdmin(admin.ModelAdmin):
    list_display = ['resultat_parent', 'sous_element', 'valeur', 'normal']
    list_filter = ['normal']
    search_fields = ['sous_element__nom', 'valeur']
@admin.register(CabinetConfiguration)
class CabinetConfigurationAdmin(admin.ModelAdmin):
    list_display = ['nom_cabinet', 'telephone', 'actif']
    list_editable = ['actif']

@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ['nom', 'prenom', 'sexe', 'telephone', 'age', 'date_creation']
    search_fields = ['nom', 'prenom', 'telephone']
    list_filter = ['sexe', 'date_creation']
    readonly_fields = ['date_creation']

@admin.register(CategorieExamen)
class CategorieExamenAdmin(admin.ModelAdmin):
    list_display = ['nom', 'ordre']  # REMPLACEZ 'description' par 'ordre'
    search_fields = ['nom']
    list_editable = ['ordre']

@admin.register(Examen)
class ExamenAdmin(admin.ModelAdmin):
    list_display = ['code', 'nom', 'categorie', 'prix', 'actif']
    search_fields = ['code', 'nom']
    list_filter = ['categorie', 'actif']
    list_editable = ['prix', 'actif']
    inlines = [SousElementExamenInline] 

@admin.register(Dossier)
class DossierAdmin(admin.ModelAdmin):
    list_display = [
        'numero', 
        'patient_link', 
        'nombre_examens',
        'montant_total_display', 
        'montant_paye_display',
        'reste_display',
        'statut_display', 
        'statut_paiement_display', 
        'date_creation'
    ]
    list_filter = [
        'statut', 
        'statut_paiement', 
        'date_creation', 
        'categories_selectionnees',
        'date_prelevement'
    ]
    search_fields = [
        'numero', 
        'patient__nom', 
        'patient__prenom',
        'medecin_prescripteur'
    ]
    readonly_fields = [
        'numero', 
        'date_creation', 
        'montant_total',
        'reste',
        'cree_par',
        'afficher_examens',
        'afficher_categories'
    ]
    filter_horizontal = ['categories_selectionnees', 'examens']
    
    fieldsets = (
        ('Informations générales', {
            'fields': (
                'numero',
                'patient',
                'medecin_prescripteur',
                'date_prelevement',
                'date_creation',
                'cree_par'
            )
        }),
        ('Examens', {
            'fields': (
                'categories_selectionnees',
                'examens',
                'afficher_categories',
                'afficher_examens'
            ),
            'classes': ('collapse',)
        }),
        ('Statuts', {
            'fields': (
                'statut',
                'statut_paiement'
            )
        }),
        ('Finances', {
            'fields': (
                'montant_total',
                'montant_paye',
                'reste'
            )
        }),
    )
    
    date_hierarchy = 'date_creation'
    list_per_page = 25
    
    def patient_link(self, obj):
        """Lien cliquable vers le patient"""
        if obj.patient:
            url = f'/admin/core/patient/{obj.patient.id}/change/'
            return format_html(
                '<a href="{}" style="color: #0066cc; font-weight: bold;">{}</a>',
                url,
                f"{obj.patient.prenom} {obj.patient.nom}"
            )
        return "-"
    patient_link.short_description = "Patient"
    
    def nombre_examens(self, obj):
        """Nombre d'examens dans le dossier"""
        count = obj.examens.count()
        if count > 0:
            return format_html(
                '<span style="background: #e3f2fd; padding: 4px 12px; border-radius: 12px; color: #1976d2; font-weight: bold;">{}</span>',
                count
            )
        return format_html('<span style="color: #999;">0</span>')
    nombre_examens.short_description = "Examens"
    
    def montant_total_display(self, obj):
        """Affichage formaté du montant total"""
        return format_html(
            '<span style="color: #d32f2f; font-weight: bold;">{:,.0f} FCFA</span>',
            obj.montant_total
        )
    montant_total_display.short_description = "Montant total"
    montant_total_display.admin_order_field = 'montant_total'
    
    def montant_paye_display(self, obj):
        """Affichage formaté du montant payé"""
        if obj.montant_paye > 0:
            return format_html(
                '<span style="color: #f57c00; font-weight: bold;">{:,.0f} FCFA</span>',
                obj.montant_paye
            )
        return format_html('<span style="color: #999;">0 FCFA</span>')
    montant_paye_display.short_description = "Montant payé"
    montant_paye_display.admin_order_field = 'montant_paye'
    
    def reste_display(self, obj):
        """Affichage formaté du reste avec couleur selon le signe"""
        reste = obj.reste
        if reste > 0:
            # À rendre (vert)
            return format_html(
                '<span style="background: #c8e6c9; padding: 4px 12px; border-radius: 12px; color: #2e7d32; font-weight: bold;">↩ {:,.0f}</span>',
                reste
            )
        elif reste < 0:
            # À payer (rouge)
            return format_html(
                '<span style="background: #ffcdd2; padding: 4px 12px; border-radius: 12px; color: #c62828; font-weight: bold;">⚠ {:,.0f}</span>',
                abs(reste)
            )
        else:
            # Solde (bleu)
            return format_html(
                '<span style="background: #bbdefb; padding: 4px 12px; border-radius: 12px; color: #1976d2; font-weight: bold;">✓ 0</span>'
            )
    reste_display.short_description = "Reste"
    reste_display.admin_order_field = 'reste'
    
    def statut_display(self, obj):
        """Affichage coloré du statut"""
        colors = {
            'enregistre': '#2196F3',
            'en_cours': '#FF9800',
            'termine': '#4CAF50'
        }
        color = colors.get(obj.statut, '#999')
        return format_html(
            '<span style="background: {}20; padding: 4px 12px; border-radius: 12px; color: {}; font-weight: bold;">{}</span>',
            color,
            color,
            obj.get_statut_display()
        )
    statut_display.short_description = "Statut"
    statut_display.admin_order_field = 'statut'
    
    def statut_paiement_display(self, obj):
        """Affichage coloré du statut de paiement"""
        colors = {
            'paye': '#4CAF50',
            'partiel': '#FF9800',
            'en_attente': '#F44336'
        }
        icons = {
            'paye': '✓',
            'partiel': '◐',
            'en_attente': '⏳'
        }
        color = colors.get(obj.statut_paiement, '#999')
        icon = icons.get(obj.statut_paiement, '?')
        return format_html(
            '<span style="background: {}20; padding: 4px 12px; border-radius: 12px; color: {}; font-weight: bold;">{} {}</span>',
            color,
            color,
            icon,
            obj.get_statut_paiement_display()
        )
    statut_paiement_display.short_description = "Paiement"
    statut_paiement_display.admin_order_field = 'statut_paiement'
    
    def afficher_examens(self, obj):
        """Liste des examens dans le dossier"""
        examens = obj.examens.all()
        if examens:
            html = '<div style="max-height: 300px; overflow-y: auto;">'
            html += '<table style="width: 100%; border-collapse: collapse;">'
            html += '<thead><tr style="background: #f5f5f5;"><th style="padding: 8px; text-align: left;">Examen</th><th style="padding: 8px; text-align: left;">Code</th><th style="padding: 8px; text-align: right;">Prix</th></tr></thead>'
            html += '<tbody>'
            for examen in examens:
                html += f'<tr style="border-bottom: 1px solid #eee;"><td style="padding: 8px;">{examen.nom}</td><td style="padding: 8px;"><code>{examen.code}</code></td><td style="padding: 8px; text-align: right; font-weight: bold;">{examen.prix:,.0f} FCFA</td></tr>'
            html += '</tbody></table></div>'
            return format_html(html)
        return format_html('<span style="color: #999;">Aucun examen</span>')
    afficher_examens.short_description = "Liste des examens"
    
    def afficher_categories(self, obj):
        """Liste des catégories sélectionnées"""
        categories = obj.categories_selectionnees.all()
        if categories:
            badges = []
            for cat in categories:
                badges.append(
                    f'<span style="background: #e3f2fd; padding: 4px 12px; border-radius: 12px; color: #1976d2; margin-right: 8px; display: inline-block; margin-bottom: 4px;">{cat.nom}</span>'
                )
            return format_html(''.join(badges))
        return format_html('<span style="color: #999;">Aucune catégorie</span>')
    afficher_categories.short_description = "Catégories"
    
    def save_model(self, request, obj, form, change):
        """Sauvegarder le dossier avec l'utilisateur créateur"""
        if not change:  # Si c'est une création
            obj.cree_par = request.user
        super().save_model(request, obj, form, change)
    
    def get_queryset(self, request):
        """Optimiser les requêtes"""
        qs = super().get_queryset(request)
        return qs.select_related('patient', 'cree_par').prefetch_related('examens', 'categories_selectionnees')
    
    # Actions personnalisées
    actions = ['marquer_comme_paye', 'marquer_comme_termine', 'exporter_csv']
    
    def marquer_comme_paye(self, request, queryset):
        """Marquer les dossiers sélectionnés comme payés"""
        updated = queryset.update(statut_paiement='paye')
        self.message_user(request, f'{updated} dossier(s) marqué(s) comme payé(s).')
    marquer_comme_paye.short_description = "✓ Marquer comme payé"
    
    def marquer_comme_termine(self, request, queryset):
        """Marquer les dossiers sélectionnés comme terminés"""
        updated = queryset.update(statut='termine')
        self.message_user(request, f'{updated} dossier(s) marqué(s) comme terminé(s).')
    marquer_comme_termine.short_description = "✓ Marquer comme terminé"
    
    def exporter_csv(self, request, queryset):
        """Exporter les dossiers en CSV"""
        import csv
        from django.http import HttpResponse
        
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="dossiers.csv"'
        
        writer = csv.writer(response)
        writer.writerow([
            'Numéro', 'Patient', 'Montant Total', 'Montant Payé', 
            'Reste', 'Statut', 'Statut Paiement', 'Date Création'
        ])
        
        for dossier in queryset:
            writer.writerow([
                dossier.numero,
                f"{dossier.patient.prenom} {dossier.patient.nom}",
                dossier.montant_total,
                dossier.montant_paye,
                dossier.reste,
                dossier.get_statut_display(),
                dossier.get_statut_paiement_display(),
                dossier.date_creation.strftime('%Y-%m-%d %H:%M')
            ])
        
        return response

@admin.register(Resultat)
class ResultatAdmin(admin.ModelAdmin):
    list_display = ['dossier', 'examen', 'valeur', 'valide', 'date_saisie', 'saisi_par']
    search_fields = ['dossier__numero', 'examen__nom']
    list_filter = ['valide', 'date_saisie']
    readonly_fields = ['date_saisie']
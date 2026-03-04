from django import forms
from .models import CategorieExamen, Patient, Dossier, Resultat, CabinetConfiguration, Examen
from django.contrib.auth.forms import AuthenticationForm

class PatientForm(forms.ModelForm):
    class Meta:
        model = Patient
        fields = ['nom', 'prenom', 'sexe', 'date_naissance', 'telephone', 'email', 'adresse']
        widgets = {
            'date_naissance': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'adresse': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'nom': forms.TextInput(attrs={'class': 'form-control'}),
            'prenom': forms.TextInput(attrs={'class': 'form-control'}),
            'sexe': forms.Select(attrs={'class': 'form-control'}),
            'telephone': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
        }
class DossierForm(forms.ModelForm):
    # Champ temporaire pour la sélection de catégorie (pas sauvegardé dans le modèle)
    categorie_temp = forms.ModelChoiceField(
        queryset=CategorieExamen.objects.all().order_by('ordre'),
        widget=forms.Select(attrs={
            'class': 'form-select form-select-lg',
            'id': 'id_categorie_temp',
        }),
        required=False,
        label="Catégorie d'examens",
        empty_label="-- Choisir une catégorie --"
    )
    
    montant_paye = forms.DecimalField(
        required=False,
        initial=0,
        widget=forms.NumberInput(attrs={
            'class': 'form-control form-control-lg',
            'id': 'id_montant_paye',
            'placeholder': '0',
            'min': '0',
            'step': '1'
        }),
        label="Montant payé par le patient (FCFA)"
    )

   
    class Meta:
        model = Dossier
        fields = ['medecin_prescripteur', 'date_prelevement', 'montant_paye']
        widgets = {
            'date_prelevement': forms.DateTimeInput(attrs={
                'type': 'datetime-local', 
                'class': 'form-control'
            }),
            'medecin_prescripteur': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nom du médecin prescripteur'
            }),
            'statut_paiement': forms.Select(attrs={
                'class': 'form-select',
                'id': 'id_statut_paiement'
            }),
            'montant_paye': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '0',
                'min': '0'
            }),
        }
        labels = {
            'medecin_prescripteur': 'Médecin prescripteur',
            'date_prelevement': 'Date de prélèvement',
            'statut_paiement': 'Statut de paiement',
            'montant_paye': 'Montant payé',
        }
# class DossierForm(forms.ModelForm):
#     examens = forms.ModelMultipleChoiceField(
#         queryset=Examen.objects.filter(actif=True),
#         widget=forms.CheckboxSelectMultiple,
#         required=True,
#         label="Examens à effectuer"
#     )
    
#     statut_paiement = forms.ChoiceField(
#         choices=Dossier.STATUT_PAIEMENT_CHOICES,
#         widget=forms.Select(attrs={'class': 'form-control'}),
#         label="Statut de paiement",
#         initial='en_attente'
#     )
    
#     class Meta:
#         model = Dossier
#         fields = ['medecin_prescripteur', 'date_prelevement', 'examens', 'statut_paiement']  # RETIREZ 'patient'
#         widgets = {
#             'date_prelevement': forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': 'form-control'}),
#             'medecin_prescripteur': forms.TextInput(attrs={'class': 'form-control'}),
#         }
# class DossierForm(forms.ModelForm):
#     examens = forms.ModelMultipleChoiceField(
#         queryset=Examen.objects.filter(actif=True),
#         widget=forms.CheckboxSelectMultiple,
#         required=True,
#         label="Examens à effectuer"
#     )
    
#     statut_paiement = forms.ChoiceField(
#         choices=Dossier.STATUT_PAIEMENT_CHOICES,
#         widget=forms.Select(attrs={'class': 'form-control'}),
#         label="Statut de paiement",
#         initial='en_attente'
#     )
    
#     class Meta:
#         model = Dossier
#         fields = ['patient', 'medecin_prescripteur', 'date_prelevement', 'examens', 'statut_paiement']  # AJOUTEZ statut_paiement
#         widgets = {
#             'date_prelevement': forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': 'form-control'}),
#             'patient': forms.Select(attrs={'class': 'form-control'}),
#             'medecin_prescripteur': forms.TextInput(attrs={'class': 'form-control'}),
#         }
class ResultatForm(forms.ModelForm):
    class Meta:
        model = Resultat
        fields = ['valeur', 'commentaire']
        widgets = {
            'valeur': forms.Textarea(attrs={'rows': 3, 'class': 'form-control', 'placeholder': 'Saisir le résultat...'}),
            'commentaire': forms.Textarea(attrs={'rows': 2, 'class': 'form-control', 'placeholder': 'Commentaire optionnel...'}),
        }

class LoginForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom d\'utilisateur'})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Mot de passe'})
    )

class CabinetConfigurationForm(forms.ModelForm):
    class Meta:
        model = CabinetConfiguration
        fields = '__all__'
        widgets = {
            'nom_cabinet': forms.TextInput(attrs={'class': 'form-control'}),
            'slogan': forms.TextInput(attrs={'class': 'form-control'}),
            'telephone': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'adresse': forms.Textarea(attrs={'rows': 2, 'class': 'form-control'}),
            'numero_agrement': forms.TextInput(attrs={'class': 'form-control'}),
            'rc': forms.TextInput(attrs={'class': 'form-control'}),
            'horaires': forms.TextInput(attrs={'class': 'form-control'}),
            'medecin_responsable': forms.TextInput(attrs={'class': 'form-control'}),
            'titre_medecin': forms.TextInput(attrs={'class': 'form-control'}),
            'texte_legal': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'texte_bon_retablissement': forms.Textarea(attrs={'rows': 2, 'class': 'form-control'}),
            'actif': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
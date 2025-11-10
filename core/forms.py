from django import forms
from .models import Patient, Dossier, Resultat, CabinetConfiguration, Examen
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
    examens = forms.ModelMultipleChoiceField(
        queryset=Examen.objects.filter(actif=True),
        widget=forms.CheckboxSelectMultiple,
        required=True,
        label="Examens à effectuer"
    )
    
    statut_paiement = forms.ChoiceField(
        choices=Dossier.STATUT_PAIEMENT_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control'}),
        label="Statut de paiement",
        initial='en_attente'
    )
    
    class Meta:
        model = Dossier
        fields = ['medecin_prescripteur', 'date_prelevement', 'examens', 'statut_paiement']  # RETIREZ 'patient'
        widgets = {
            'date_prelevement': forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': 'form-control'}),
            'medecin_prescripteur': forms.TextInput(attrs={'class': 'form-control'}),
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
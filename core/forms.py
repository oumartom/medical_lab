from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Patient, Dossier, Resultat, Examen

class LoginForm(forms.Form):
    username = forms.CharField(
        label='Nom d\'utilisateur',
        max_length=150,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom d\'utilisateur'})
    )
    password = forms.CharField(
        label='Mot de passe',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Mot de passe'})
    )

class PatientForm(forms.ModelForm):
    class Meta:
        model = Patient
        fields = ['nom', 'prenom', 'date_naissance', 'sexe', 'telephone', 'adresse', 'email']
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control'}),
            'prenom': forms.TextInput(attrs={'class': 'form-control'}),
            'date_naissance': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'sexe': forms.Select(attrs={'class': 'form-control'}),
            'telephone': forms.TextInput(attrs={'class': 'form-control'}),
            'adresse': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
        }

class DossierForm(forms.ModelForm):
    examens = forms.ModelMultipleChoiceField(
        queryset=Examen.objects.filter(actif=True),
        widget=forms.CheckboxSelectMultiple,
        label='Examens à effectuer'
    )
    statut_paiement = forms.ChoiceField(
        choices=Dossier.STATUT_PAIEMENT_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control'}),
        label='Statut de paiement'
    )
    
    class Meta:
        model = Dossier
        fields = ['examens', 'statut_paiement']

class ResultatForm(forms.ModelForm):
    class Meta:
        model = Resultat
        fields = ['examen', 'valeur', 'commentaire']
        widgets = {
            'examen': forms.Select(attrs={'class': 'form-control'}),
            'valeur': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'commentaire': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
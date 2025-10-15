from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class UserProfile(models.Model):
    ROLE_CHOICES = [
        ('admin', 'Administrateur'),
        ('caissier', 'Caissier'),
        ('laborantin', 'Laborantin'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    telephone = models.CharField(max_length=20, blank=True, null=True)
    
    def __str__(self):
        return f"{self.user.get_full_name()} - {self.get_role_display()}"
    
    class Meta:
        verbose_name = "Profil Utilisateur"
        verbose_name_plural = "Profils Utilisateurs"


class Patient(models.Model):
    SEXE_CHOICES = [
        ('M', 'Masculin'),
        ('F', 'Féminin'),
    ]
    
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    date_naissance = models.DateField()
    sexe = models.CharField(max_length=1, choices=SEXE_CHOICES)
    telephone = models.CharField(max_length=20)
    adresse = models.TextField(blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.nom} {self.prenom}"
    
    @property
    def age(self):
        today = timezone.now().date()
        return today.year - self.date_naissance.year - ((today.month, today.day) < (self.date_naissance.month, self.date_naissance.day))
    
    class Meta:
        verbose_name = "Patient"
        verbose_name_plural = "Patients"
        ordering = ['-date_creation']


class CategorieExamen(models.Model):
    nom = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)
    
    def __str__(self):
        return self.nom
    
    class Meta:
        verbose_name = "Catégorie d'Examen"
        verbose_name_plural = "Catégories d'Examens"


class Examen(models.Model):
    code = models.CharField(max_length=20, unique=True)
    nom = models.CharField(max_length=200)
    categorie = models.ForeignKey(CategorieExamen, on_delete=models.SET_NULL, null=True, related_name='examens')
    prix = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField(blank=True, null=True)
    actif = models.BooleanField(default=True)
    
    def __str__(self):
        return f"{self.code} - {self.nom}"
    
    class Meta:
        verbose_name = "Examen"
        verbose_name_plural = "Examens"
        ordering = ['code']


class Dossier(models.Model):
    STATUT_CHOICES = [
        ('enregistre', 'Enregistré'),
        ('en_cours', 'En cours d\'analyse'),
        ('termine', 'Terminé'),
    ]
    
    STATUT_PAIEMENT_CHOICES = [
        ('paye', 'Payé'),
        ('en_attente', 'En attente'),
    ]
    
    numero = models.CharField(max_length=50, unique=True, editable=False)
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='dossiers')
    examens = models.ManyToManyField(Examen, related_name='dossiers')
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='enregistre')
    statut_paiement = models.CharField(max_length=20, choices=STATUT_PAIEMENT_CHOICES, default='en_attente')
    montant_total = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    date_creation = models.DateTimeField(auto_now_add=True)
    cree_par = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='dossiers_crees')
    
    def save(self, *args, **kwargs):
        if not self.numero:
            from django.utils import timezone
            now = timezone.now()
            prefix = now.strftime('%Y%m%d')
            last_dossier = Dossier.objects.filter(numero__startswith=prefix).order_by('-numero').first()
            if last_dossier:
                last_number = int(last_dossier.numero[-4:])
                new_number = last_number + 1
            else:
                new_number = 1
            self.numero = f"{prefix}{new_number:04d}"
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"Dossier {self.numero} - {self.patient}"
    
    class Meta:
        verbose_name = "Dossier"
        verbose_name_plural = "Dossiers"
        ordering = ['-date_creation']


class Resultat(models.Model):
    dossier = models.ForeignKey(Dossier, on_delete=models.CASCADE, related_name='resultats')
    examen = models.ForeignKey(Examen, on_delete=models.CASCADE)
    valeur = models.TextField()
    commentaire = models.TextField(blank=True, null=True)
    valide = models.BooleanField(default=False)
    date_saisie = models.DateTimeField(auto_now_add=True)
    saisi_par = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='resultats_saisis')
    date_validation = models.DateTimeField(null=True, blank=True)
    valide_par = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='resultats_valides')
    
    def __str__(self):
        return f"Résultat {self.examen} - Dossier {self.dossier.numero}"
    
    class Meta:
        verbose_name = "Résultat"
        verbose_name_plural = "Résultats"
        unique_together = ['dossier', 'examen']


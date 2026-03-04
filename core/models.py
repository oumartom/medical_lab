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

class CabinetConfiguration(models.Model):
    nom_cabinet = models.CharField(max_length=200, default="LABORATOIRE BÉTHANIE")
    slogan = models.CharField(max_length=300, default="ANALYSES BIOMÉDICALES - BILAN DE SANTÉ")
    telephone = models.CharField(max_length=100, default="673 026 232 / 691 890 791")
    email = models.EmailField(default="laboratoirebethaniesant@gmail.com")
    adresse = models.TextField(default="Meilen Mini Ferme, Immeuble face quincaillerie FOKOU")
    numero_agrement = models.CharField(max_length=100, default="M0216124971632")
    rc = models.CharField(max_length=100, default="RC/YA0/2016/B/212")
    logo = models.ImageField(upload_to='config/', blank=True, null=True)
    horaires = models.CharField(max_length=100, default="OUVERT 24H/24")
    medecin_responsable = models.CharField(max_length=100, default="Dr DONCTSA JACQUELINE")
    titre_medecin = models.CharField(max_length=100, default="Médecin Biologiste")
    texte_legal = models.TextField(default="Conformément aux textes en vigueur...")
    texte_bon_retablissement = models.TextField(default="L'équipe du Laboratoire Béthanie vous souhaite un bon rétablissement")
    actif = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = "Configuration du Laboratoire"
    
    def __str__(self):
        return self.nom_cabinet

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
        return f"{self.prenom} {self.nom}"
    
    @property
    def age(self):
        today = timezone.now().date()
        return today.year - self.date_naissance.year - ((today.month, today.day) < (self.date_naissance.month, self.date_naissance.day))
    
    class Meta:
        verbose_name = "Patient"
        verbose_name_plural = "Patients"
        ordering = ['-date_creation']

class CategorieExamen(models.Model):
    nom = models.CharField(max_length=100)
    ordre = models.IntegerField(default=0)
    
    class Meta:
        ordering = ['ordre']
        verbose_name = "Catégorie d'Examen"
        verbose_name_plural = "Catégories d'Examens"
    
    def __str__(self):
        return self.nom

class Examen(models.Model):
    code = models.CharField(max_length=20)
    nom = models.CharField(max_length=200)
    categorie = models.ForeignKey(CategorieExamen, on_delete=models.CASCADE, related_name='examens')  # AJOUTEZ related_name
    unite_mesure = models.CharField(max_length=50, blank=True)
    valeur_min = models.FloatField(null=True, blank=True)
    valeur_max = models.FloatField(null=True, blank=True)
    prix = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField(blank=True, null=True)
    actif = models.BooleanField(default=True)
    
    def __str__(self):
        return f"{self.code} - {self.nom}"
    
    class Meta:
        verbose_name = "Examen"
        verbose_name_plural = "Examens"
        ordering = ['categorie__ordre', 'code']

# class Dossier(models.Model):
#     STATUT_CHOICES = [
#         ('enregistre', 'Enregistré'),
#         ('en_cours', 'En cours d\'analyse'),
#         ('termine', 'Terminé'),
#     ]
    
#     STATUT_PAIEMENT_CHOICES = [
#         ('paye', 'Payé'),
#         ('en_attente', 'En attente'),
#     ]
    
#     numero = models.CharField(max_length=50, unique=True)
#     patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='dossiers')
#     categories = models.ManyToManyField(CategorieExamen, related_name='dossiers')  # NOUVEAU
#     examens = models.ManyToManyField(Examen, related_name='dossiers')
#     date_creation = models.DateTimeField(auto_now_add=True)
#     date_prelevement = models.DateTimeField(null=True, blank=True)
#     medecin_prescripteur = models.CharField(max_length=100, blank=True)
#     statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='enregistre')
#     statut_paiement = models.CharField(max_length=20, choices=STATUT_PAIEMENT_CHOICES, default='en_attente')
#     montant_total = models.DecimalField(max_digits=10, decimal_places=2, default=0)
#     cree_par = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='dossiers_crees')
    
#     def save(self, *args, **kwargs):
#         if not self.numero:
#             now = timezone.now()
#             prefix = now.strftime('%Y%m%d')
#             last_dossier = Dossier.objects.filter(numero__startswith=prefix).order_by('-numero').first()
#             if last_dossier:
#                 last_number = int(last_dossier.numero[-4:])
#                 new_number = last_number + 1
#             else:
#                 new_number = 1
#             self.numero = f"{prefix}{new_number:04d}"
        
#         super().save(*args, **kwargs)
    
#     def __str__(self):
#         return f"Dossier {self.numero} - {self.patient}"
    
#     class Meta:
#         verbose_name = "Dossier"
#         verbose_name_plural = "Dossiers"
#         ordering = ['-date_creation']
class Dossier(models.Model):
    STATUT_CHOICES = [
        ('enregistre', 'Enregistré'),
        ('en_cours', 'En cours d\'analyse'),
        ('termine', 'Terminé'),
    ]
    
    STATUT_PAIEMENT_CHOICES = [
        ('paye', 'Payé'),
        ('partiel', 'Paiement partiel'),
        ('en_attente', 'En attente'),
    ]
    
    numero = models.CharField(max_length=50, unique=True)
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='dossiers')
    examens = models.ManyToManyField(Examen, related_name='dossiers')
    categories_selectionnees = models.ManyToManyField(CategorieExamen, blank=True, related_name='dossiers')
    date_creation = models.DateTimeField(auto_now_add=True)
    date_prelevement = models.DateTimeField(null=True, blank=True)
    medecin_prescripteur = models.CharField(max_length=100, blank=True)
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='enregistre')
    statut_paiement = models.CharField(max_length=20, choices=STATUT_PAIEMENT_CHOICES, default='en_attente')
    montant_total = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    montant_paye = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    reste = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    cree_par = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='dossiers_crees')
    conclusion_medicale = models.TextField(
        blank=True, 
        null=True,
        verbose_name="Conclusion médicale",
        help_text="Conclusion et recommandations personnalisées du médecin"
    )
    def save(self, *args, **kwargs):
        if not self.numero:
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
# class Dossier(models.Model):
#     STATUT_CHOICES = [
#         ('enregistre', 'Enregistré'),
#         ('en_cours', 'En cours d\'analyse'),
#         ('termine', 'Terminé'),
#     ]
    
#     STATUT_PAIEMENT_CHOICES = [
#         ('paye', 'Payé'),
#         ('en_attente', 'En attente'),
#     ]
    
#     numero = models.CharField(max_length=50, unique=True)
#     patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='dossiers')
#     examens = models.ManyToManyField(Examen, related_name='dossiers')
#     date_creation = models.DateTimeField(auto_now_add=True)
#     date_prelevement = models.DateTimeField(null=True, blank=True)
#     medecin_prescripteur = models.CharField(max_length=100, blank=True)
#     statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='enregistre')
#     statut_paiement = models.CharField(max_length=20, choices=STATUT_PAIEMENT_CHOICES, default='en_attente')
#     montant_total = models.DecimalField(max_digits=10, decimal_places=2, default=0)
#     cree_par = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='dossiers_crees')
#     montant_paye = models.DecimalField(max_digits=10, decimal_places=2, default=0)
#     def save(self, *args, **kwargs):
#         if not self.numero:
#             now = timezone.now()
#             prefix = now.strftime('%Y%m%d')
#             last_dossier = Dossier.objects.filter(numero__startswith=prefix).order_by('-numero').first()
#             if last_dossier:
#                 last_number = int(last_dossier.numero[-4:])
#                 new_number = last_number + 1
#             else:
#                 new_number = 1
#             self.numero = f"{prefix}{new_number:04d}"
        
#         super().save(*args, **kwargs)
    
#     def __str__(self):
#         return f"Dossier {self.numero} - {self.patient}"
    
#     class Meta:
#         verbose_name = "Dossier"
#         verbose_name_plural = "Dossiers"
#         ordering = ['-date_creation']

class Resultat(models.Model):
    dossier = models.ForeignKey(Dossier, on_delete=models.CASCADE, related_name='resultats')
    examen = models.ForeignKey(Examen, on_delete=models.CASCADE)
    valeur = models.TextField()
    commentaire = models.TextField(blank=True, null=True)
    normal = models.BooleanField(default=True)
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

class SousElementExamen(models.Model):
    """Sous-éléments pour les examens complexes comme la NFS"""
    examen_parent = models.ForeignKey(Examen, on_delete=models.CASCADE, related_name='sous_elements')
    nom = models.CharField(max_length=200)
    code = models.CharField(max_length=20, blank=True)
    unite_mesure = models.CharField(max_length=50, blank=True)
    valeur_min = models.FloatField(null=True, blank=True)
    valeur_max = models.FloatField(null=True, blank=True)
    ordre = models.IntegerField(default=0)
    
    class Meta:
        ordering = ['ordre']
        verbose_name = "Sous-élément d'examen"
        verbose_name_plural = "Sous-éléments d'examen"
    
    def __str__(self):
        return f"{self.examen_parent.code} - {self.nom}"

class ResultatSousElement(models.Model):
    """Résultats pour les sous-éléments"""
    resultat_parent = models.ForeignKey(Resultat, on_delete=models.CASCADE, related_name='sous_resultats')
    sous_element = models.ForeignKey(SousElementExamen, on_delete=models.CASCADE)
    valeur = models.CharField(max_length=50, blank=True)
    normal = models.BooleanField(default=True)
    
    class Meta:
        unique_together = ['resultat_parent', 'sous_element']
        verbose_name = "Résultat de sous-élément"
        verbose_name_plural = "Résultats de sous-éléments"
    
    def __str__(self):
        return f"{self.sous_element.nom}: {self.valeur}"
    
def get_configuration_active():
    try:
        return CabinetConfiguration.objects.get(actif=True)
    except CabinetConfiguration.DoesNotExist:
        return CabinetConfiguration.objects.create(actif=True)
    
def verifier_resultats_complets(dossier):
    """
    Vérifie si TOUS les résultats d'un dossier sont validés.
    Les sous-éléments sont optionnels : si un examen en a, ils doivent être remplis.
    """
    # Si aucun résultat n'existe
    if not dossier.resultats.exists():
        return False
    
    # Vérifier que chaque examen a un résultat validé
    resultats_valides = dossier.resultats.filter(valide=True)
    if resultats_valides.count() != dossier.examens.count():
        return False
    
    # Vérifier les sous-éléments pour les résultats validés
    for resultat in resultats_valides:
        # Si l'examen a des sous-éléments configurés
        if resultat.examen.sous_elements.exists():
            # Chaque sous-résultat doit avoir une valeur
            for sous_resultat in resultat.sous_resultats.all():
                if not sous_resultat.valeur or sous_resultat.valeur.strip() == '':
                    return False
    
    return True
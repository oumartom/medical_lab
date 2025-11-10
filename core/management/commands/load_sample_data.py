# core/management/commands/load_sample_data.py
import os
import random
from datetime import date, timedelta
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User, Group
from core.models import (
    UserProfile, CabinetConfiguration, Patient, 
    CategorieExamen, Examen, Dossier, Resultat
)

class Command(BaseCommand):
    help = 'Charge des données de démonstration pour le laboratoire médical'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Début du chargement des données de démonstration...'))
        
        # 1. Créer la configuration du cabinet
        self.create_configuration()
        
        # 2. Créer les groupes et utilisateurs
        self.create_groups_and_users()
        
        # 3. Créer les catégories d'examens
        categories = self.create_categories()
        
        # 4. Créer les examens
        examens = self.create_examens(categories)
        
        # 5. Créer les patients
        patients = self.create_patients()
        
        # 6. Créer les dossiers et résultats
        self.create_dossiers_et_resultats(patients, examens)
        
        self.stdout.write(self.style.SUCCESS('✅ Données de démonstration chargées avec succès!'))

    def create_configuration(self):
        """Crée la configuration du laboratoire"""
        # Supprimer toute configuration existante pour éviter les doublons
        CabinetConfiguration.objects.filter(actif=True).update(actif=False)
        
        config = CabinetConfiguration.objects.create(
            nom_cabinet='LABORATOIRE BÉTHANIE',
            slogan='ANALYSES BIOMÉDICALES - BILAN DE SANTÉ',
            telephone='673 026 232 / 691 890 791',
            email='laboratoirebethaniesant@gmail.com',
            adresse='Meilen Mini Ferme, Immeuble face quincaillerie FOKOU, Yaoundé',
            numero_agrement='M0216124971632',
            rc='RC/YA0/2016/B/212',
            horaires='OUVERT 24H/24',
            medecin_responsable='Dr DONCTSA JACQUELINE',
            titre_medecin='Médecin Biologiste',
            texte_legal='Conformément aux textes en vigueur, cet échantillon pourra être conservé dans un intérêt de fin de contrôle qualité.',
            texte_bon_retablissement='L\'équipe du Laboratoire Béthanie vous souhaite un bon rétablissement',
            actif=True
        )
        self.stdout.write(self.style.SUCCESS('✅ Configuration du laboratoire créée'))

    def create_groups_and_users(self):
        """Crée les groupes et utilisateurs de test"""
        # Créer les groupes
        groups = ['admin', 'caissier', 'laborantin']
        
        for group_name in groups:
            group, created = Group.objects.get_or_create(name=group_name)
            if created:
                self.stdout.write(self.style.SUCCESS(f'✅ Groupe {group_name} créé'))

        # Créer les utilisateurs de test
        users_data = [
            {'username': 'admin', 'password': 'admin123', 'role': 'admin', 'email': 'admin@bethanie.cm', 'first_name': 'Jean', 'last_name': 'ADMIN'},
            {'username': 'caissier', 'password': 'caissier123', 'role': 'caissier', 'email': 'caissier@bethanie.cm', 'first_name': 'Marie', 'last_name': 'CAISSIER'},
            {'username': 'laborantin', 'password': 'labo123', 'role': 'laborantin', 'email': 'labo@bethanie.cm', 'first_name': 'Pierre', 'last_name': 'LABORANTIN'},
        ]

        for user_data in users_data:
            # Vérifier si l'utilisateur existe déjà
            if User.objects.filter(username=user_data['username']).exists():
                self.stdout.write(self.style.WARNING(f'⚠️ Utilisateur {user_data["username"]} existe déjà'))
                continue
                
            user = User.objects.create(
                username=user_data['username'],
                email=user_data['email'],
                first_name=user_data['first_name'],
                last_name=user_data['last_name'],
                is_staff=True,
                is_active=True
            )
            user.set_password(user_data['password'])
            user.save()
            
            # Créer le profil utilisateur
            UserProfile.objects.create(
                user=user,
                role=user_data['role'],
                telephone=f'67{random.randint(1000000, 9999999)}'
            )
            
            # Ajouter au groupe
            group = Group.objects.get(name=user_data['role'])
            user.groups.add(group)
            
            self.stdout.write(self.style.SUCCESS(f'✅ Utilisateur {user_data["username"]} créé'))

    def create_categories(self):
        """Crée les catégories d'examens"""
        categories_data = [
            {'nom': 'HÉMATOLOGIE', 'ordre': 1},
            {'nom': 'BIOCHIMIE SANGUINE', 'ordre': 2},
            {'nom': 'BILAN HÉPATIQUE', 'ordre': 3},
            {'nom': 'BILAN RÉNAL', 'ordre': 4},
            {'nom': 'BILAN LIPIDIQUE', 'ordre': 5},
        ]
        
        categories = []
        for cat_data in categories_data:
            categorie, created = CategorieExamen.objects.get_or_create(
                nom=cat_data['nom'],
                defaults={'ordre': cat_data['ordre']}
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'✅ Catégorie {cat_data["nom"]} créée'))
            categories.append(categorie)
        
        return categories

    def create_examens(self, categories):
        """Crée les examens médicaux"""
        examens_data = [
            # HÉMATOLOGIE
            {'code': 'NFS', 'nom': 'Numération Formule Sanguine', 'categorie': categories[0], 'prix': 8000},
            {'code': 'GB', 'nom': 'Globules Blancs', 'categorie': categories[0], 'prix': 2500, 'unite_mesure': 'G/L', 'valeur_min': 4.0, 'valeur_max': 10.0},
            {'code': 'HB', 'nom': 'Hémoglobine', 'categorie': categories[0], 'prix': 2500, 'unite_mesure': 'g/dL', 'valeur_min': 13.0, 'valeur_max': 17.0},
            
            # BIOCHIMIE SANGUINE
            {'code': 'GLY', 'nom': 'Glycémie à jeun', 'categorie': categories[1], 'prix': 1500, 'unite_mesure': 'g/L', 'valeur_min': 0.70, 'valeur_max': 1.10},
            {'code': 'CRP', 'nom': 'Protéine C Réactive', 'categorie': categories[1], 'prix': 4000, 'unite_mesure': 'mg/L', 'valeur_min': 0, 'valeur_max': 6},
            
            # BILAN HÉPATIQUE
            {'code': 'TGO', 'nom': 'Transaminases ASAT', 'categorie': categories[2], 'prix': 3000, 'unite_mesure': 'UI/L', 'valeur_min': 10, 'valeur_max': 40},
            {'code': 'TGP', 'nom': 'Transaminases ALAT', 'categorie': categories[2], 'prix': 3000, 'unite_mesure': 'UI/L', 'valeur_min': 10, 'valeur_max': 40},
            
            # BILAN RÉNAL
            {'code': 'UREE', 'nom': 'Urée Sanguine', 'categorie': categories[3], 'prix': 2000, 'unite_mesure': 'mmol/L', 'valeur_min': 2.5, 'valeur_max': 7.5},
            {'code': 'CREAT', 'nom': 'Créatininémie', 'categorie': categories[3], 'prix': 2000, 'unite_mesure': 'µmol/L', 'valeur_min': 60, 'valeur_max': 110},
            
            # BILAN LIPIDIQUE
            {'code': 'CHOL', 'nom': 'Cholestérol Total', 'categorie': categories[4], 'prix': 2500, 'unite_mesure': 'g/L', 'valeur_min': 1.50, 'valeur_max': 2.50},
        ]
        
        examens = []
        for exam_data in examens_data:
            # Vérifier si l'examen existe déjà
            if Examen.objects.filter(code=exam_data['code']).exists():
                examen = Examen.objects.get(code=exam_data['code'])
                self.stdout.write(self.style.WARNING(f'⚠️ Examen {exam_data["code"]} existe déjà'))
            else:
                examen = Examen.objects.create(
                    code=exam_data['code'],
                    nom=exam_data['nom'],
                    categorie=exam_data['categorie'],
                    prix=exam_data['prix'],
                    unite_mesure=exam_data.get('unite_mesure', ''),
                    valeur_min=exam_data.get('valeur_min'),
                    valeur_max=exam_data.get('valeur_max'),
                    actif=True
                )
                self.stdout.write(self.style.SUCCESS(f'✅ Examen {exam_data["code"]} créé'))
            
            examens.append(examen)
        
        return examens

    def create_patients(self):
        """Crée des patients de test"""
        patients_data = [
            {'prenom': 'Jean', 'nom': 'DUPONT', 'sexe': 'M', 'date_naissance': date(1985, 6, 15), 'telephone': '690123456'},
            {'prenom': 'Marie', 'nom': 'MARTIN', 'sexe': 'F', 'date_naissance': date(1990, 3, 22), 'telephone': '691234567'},
            {'prenom': 'Pierre', 'nom': 'DURAND', 'sexe': 'M', 'date_naissance': date(1978, 11, 8), 'telephone': '692345678'},
        ]
        
        patients = []
        for patient_data in patients_data:
            # Vérifier si le patient existe déjà
            if Patient.objects.filter(telephone=patient_data['telephone']).exists():
                patient = Patient.objects.get(telephone=patient_data['telephone'])
                self.stdout.write(self.style.WARNING(f'⚠️ Patient {patient_data["prenom"]} {patient_data["nom"]} existe déjà'))
            else:
                patient = Patient.objects.create(**patient_data)
                self.stdout.write(self.style.SUCCESS(f'✅ Patient {patient_data["prenom"]} {patient_data["nom"]} créé'))
            
            patients.append(patient)
        
        return patients

    def create_dossiers_et_resultats(self, patients, examens):
        """Crée des dossiers et résultats de test"""
        medecins = ['Dr NGUEMBA', 'Dr TCHINDA', 'Dr MBARGA']
        
        # Créer 5 dossiers de démonstration
        for i in range(5):
            patient = random.choice(patients)
            medecin = random.choice(medecins)
            
            # Créer le dossier
            dossier = Dossier.objects.create(
                patient=patient,
                medecin_prescripteur=medecin,
                statut=random.choice(['enregistre', 'en_cours', 'termine']),
                statut_paiement=random.choice(['paye', 'en_attente']),
                cree_par=User.objects.filter(profile__role='caissier').first(),
                date_prelevement=date.today() - timedelta(days=random.randint(0, 30))
            )
            
            # Ajouter des examens aléatoires au dossier
            nb_examens = random.randint(2, 4)
            examens_choisis = random.sample([e for e in examens if e.actif], nb_examens)
            dossier.examens.set(examens_choisis)
            
            # Calculer et sauvegarder le montant total
            montant_total = sum(examen.prix for examen in examens_choisis)
            dossier.montant_total = montant_total
            dossier.save()
            
            # Créer les résultats pour les examens
            laborantin = User.objects.filter(profile__role='laborantin').first()
            for examen in examens_choisis:
                valeur = None
                normal = True
                
                if examen.valeur_min is not None and examen.valeur_max is not None:
                    # Générer une valeur aléatoire dans la plage normale
                    valeur = random.uniform(examen.valeur_min, examen.valeur_max)
                    valeur = f"{valeur:.2f}"
                else:
                    # Pour les examens sans plage de référence
                    valeur = "Normal"
                
                # Créer le résultat
                resultat = Resultat.objects.create(
                    dossier=dossier,
                    examen=examen,
                    valeur=valeur,
                    saisi_par=laborantin
                )
            
            self.stdout.write(self.style.SUCCESS(f'✅ Dossier {dossier.numero} créé avec {nb_examens} examens'))
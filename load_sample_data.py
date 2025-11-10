# add_sample_data.py (à placer à la racine du projet)
import os
import django
import random
from datetime import date, timedelta

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'medical_lab.settings')
django.setup()

from django.contrib.auth.models import User, Group
from core.models import UserProfile, CabinetConfiguration, Patient, CategorieExamen, Examen, Dossier, Resultat

def create_sample_data():
    print("🔧 Création des données de démonstration...")
    
    # Configuration de base
    config, created = CabinetConfiguration.objects.get_or_create(actif=True)
    if created:
        print("✅ Configuration créée")
    
    # Créer quelques patients
    patients_data = [
        {'prenom': 'Test', 'nom': 'PATIENT', 'sexe': 'M', 'date_naissance': date(1990, 1, 1), 'telephone': '690000001'},
        {'prenom': 'Demo', 'nom': 'USER', 'sexe': 'F', 'date_naissance': date(1985, 5, 15), 'telephone': '690000002'},
    ]
    
    for data in patients_data:
        patient, created = Patient.objects.get_or_create(telephone=data['telephone'], defaults=data)
        if created:
            print(f"✅ Patient {data['prenom']} {data['nom']} créé")
    
    # Créer un dossier de démonstration
    if Patient.objects.exists() and Examen.objects.exists():
        patient = Patient.objects.first()
        examens = Examen.objects.filter(actif=True)[:3]
        
        dossier = Dossier.objects.create(
            patient=patient,
            medecin_prescripteur="Dr TEST",
            statut='en_cours'
        )
        dossier.examens.set(examens)
        dossier.montant_total = sum(e.prix for e in examens)
        dossier.save()
        
        print(f"✅ Dossier de démonstration {dossier.numero} créé")
    
    print("🎉 Données de démonstration prêtes!")

if __name__ == "__main__":
    create_sample_data()
#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'medical_lab.settings')
django.setup()

from core.models import CategorieExamen, Examen

categories = [
    {'nom': 'Hématologie', 'description': 'Analyses sanguines'},
    {'nom': 'Biochimie', 'description': 'Analyses biochimiques'},
    {'nom': 'Microbiologie', 'description': 'Analyses microbiologiques'},
    {'nom': 'Sérologie', 'description': 'Tests sérologiques'},
]

examens = [
    {'code': 'HEM001', 'nom': 'Numération Formule Sanguine (NFS)', 'categorie': 'Hématologie', 'prix': 5000},
    {'code': 'HEM002', 'nom': 'Groupe sanguin', 'categorie': 'Hématologie', 'prix': 3000},
    {'code': 'HEM003', 'nom': 'Taux d\'hémoglobine', 'categorie': 'Hématologie', 'prix': 2500},
    {'code': 'BIO001', 'nom': 'Glycémie', 'categorie': 'Biochimie', 'prix': 2000},
    {'code': 'BIO002', 'nom': 'Créatininémie', 'categorie': 'Biochimie', 'prix': 3000},
    {'code': 'BIO003', 'nom': 'Transaminases (ASAT/ALAT)', 'categorie': 'Biochimie', 'prix': 4000},
    {'code': 'BIO004', 'nom': 'Cholestérol total', 'categorie': 'Biochimie', 'prix': 3500},
    {'code': 'MIC001', 'nom': 'ECBU (Examen Cytobactériologique des Urines)', 'categorie': 'Microbiologie', 'prix': 4500},
    {'code': 'MIC002', 'nom': 'Coproculture', 'categorie': 'Microbiologie', 'prix': 5000},
    {'code': 'SER001', 'nom': 'Test de grossesse', 'categorie': 'Sérologie', 'prix': 2500},
    {'code': 'SER002', 'nom': 'VIH (Dépistage)', 'categorie': 'Sérologie', 'prix': 3000},
    {'code': 'SER003', 'nom': 'Hépatite B (HBsAg)', 'categorie': 'Sérologie', 'prix': 5000},
]

for cat_data in categories:
    cat, created = CategorieExamen.objects.get_or_create(
        nom=cat_data['nom'],
        defaults={'description': cat_data['description']}
    )
    if created:
        print(f"Catégorie créée: {cat.nom}")

for exam_data in examens:
    categorie = CategorieExamen.objects.get(nom=exam_data['categorie'])
    exam, created = Examen.objects.get_or_create(
        code=exam_data['code'],
        defaults={
            'nom': exam_data['nom'],
            'categorie': categorie,
            'prix': exam_data['prix'],
            'actif': True
        }
    )
    if created:
        print(f"Examen créé: {exam.code} - {exam.nom}")

print("\nDonnées d'exemple chargées avec succès!")

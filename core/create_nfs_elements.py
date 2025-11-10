from core.models import Examen, SousElementExamen, CategorieExamen

def creer_nfs_elements():
    # Créer ou récupérer la catégorie Hématologie
    categorie, created = CategorieExamen.objects.get_or_create(
        nom="HÉMATOLOGIE",
        defaults={'ordre': 1}
    )
    
    # Créer l'examen NFS
    nfs, created = Examen.objects.get_or_create(
        code="NFS",
        defaults={
            'nom': "NUMÉRATION FORMULE SANGUINE (NFS)",
            'categorie': categorie,
            'prix': 15000,
            'description': "Analyse complète de la numération formule sanguine"
        }
    )
    
    # Sous-éléments de la NFS
    sous_elements = [
        {'nom': 'Leucocytes', 'code': 'LEU', 'unite_mesure': 'mm³', 'valeur_min': 4000, 'valeur_max': 10000, 'ordre': 1},
        {'nom': 'Hématies', 'code': 'HEM', 'unite_mesure': '10⁶/mm³', 'valeur_min': 4.2, 'valeur_max': 5.7, 'ordre': 2},
        {'nom': 'Hémoglobine', 'code': 'HGB', 'unite_mesure': 'g/dL', 'valeur_min': 13, 'valeur_max': 17, 'ordre': 3},
        {'nom': 'Hématocrite', 'code': 'HCT', 'unite_mesure': '%', 'valeur_min': 40, 'valeur_max': 52, 'ordre': 4},
        {'nom': 'VGM', 'code': 'VGM', 'unite_mesure': 'fL', 'valeur_min': 80, 'valeur_max': 95, 'ordre': 5},
        {'nom': 'TCMH', 'code': 'TCMH', 'unite_mesure': 'pg', 'valeur_min': 28, 'valeur_max': 32, 'ordre': 6},
        {'nom': 'CCMH', 'code': 'CCMH', 'unite_mesure': 'g/dL', 'valeur_min': 30, 'valeur_max': 35, 'ordre': 7},
        {'nom': 'Polynucléaires Neutrophiles', 'code': 'NEUT', 'unite_mesure': '%', 'valeur_min': 40, 'valeur_max': 75, 'ordre': 8},
        {'nom': 'Polynucléaires Neutrophiles', 'code': 'NEUT_A', 'unite_mesure': 'mm³', 'valeur_min': 2000, 'valeur_max': 7500, 'ordre': 9},
        {'nom': 'Polynucléaires Eosinophiles', 'code': 'EOS', 'unite_mesure': '%', 'valeur_min': 1, 'valeur_max': 4, 'ordre': 10},
        {'nom': 'Polynucléaires Eosinophiles', 'code': 'EOS_A', 'unite_mesure': 'mm³', 'valeur_min': 100, 'valeur_max': 400, 'ordre': 11},
        {'nom': 'Polynucléaires Basophiles', 'code': 'BASO', 'unite_mesure': '%', 'valeur_min': 0, 'valeur_max': 1, 'ordre': 12},
        {'nom': 'Polynucléaires Basophiles', 'code': 'BASO_A', 'unite_mesure': 'mm³', 'valeur_min': 0, 'valeur_max': 100, 'ordre': 13},
        {'nom': 'Lymphocytes', 'code': 'LYMP', 'unite_mesure': '%', 'valeur_min': 20, 'valeur_max': 45, 'ordre': 14},
        {'nom': 'Lymphocytes', 'code': 'LYMP_A', 'unite_mesure': 'mm³', 'valeur_min': 1500, 'valeur_max': 4000, 'ordre': 15},
        {'nom': 'Monocytes', 'code': 'MONO', 'unite_mesure': '%', 'valeur_min': 2, 'valeur_max': 8, 'ordre': 16},
        {'nom': 'Monocytes', 'code': 'MONO_A', 'unite_mesure': 'mm³', 'valeur_min': 200, 'valeur_max': 800, 'ordre': 17},
        {'nom': 'Plaquettes', 'code': 'PLAQ', 'unite_mesure': '10³/mm³', 'valeur_min': 150, 'valeur_max': 450, 'ordre': 18},
    ]
    
    for element in sous_elements:
        SousElementExamen.objects.get_or_create(
            examen_parent=nfs,
            nom=element['nom'],
            defaults=element
        )
    
    print("Sous-éléments NFS créés avec succès!")

# Exécuter dans le shell Django
# python manage.py shell
# from core.create_nfs_elements import creer_nfs_elements
# creer_nfs_elements()